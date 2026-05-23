"""
NEXUS PRIME - Model Provider Abstraction
Enhanced with latency-aware, RAM-aware, context-aware,
availability-aware, and hardware-aware routing.
"""
import asyncio
import time
import json
import psutil
import uuid
from typing import Any, Dict, List, Optional, AsyncGenerator
from dataclasses import dataclass, field
from enum import Enum

from nexus_prime.core.events import Event, EventType, event_bus
from nexus_prime.config.settings import config

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False

class ProviderStatus(Enum):
    UNKNOWN = "unknown"
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"

@dataclass
class ModelCapability:
    name: str
    context_length: int = 4096
    supports_vision: bool = False
    supports_tools: bool = False
    supports_streaming: bool = True
    speed_rating: int = 5
    quality_rating: int = 5
    vram_mb: int = 4096

@dataclass
class RoutingDecision:
    provider: str
    model: str
    reason: str
    estimated_latency_ms: float
    confidence: float

class BaseProvider:
    def __init__(self, name: str, base_url: str, api_key: str = ""):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.status = ProviderStatus.UNKNOWN
        self._latency_history: List[float] = []

    async def close(self):
        pass

    def get_avg_latency_ms(self) -> float:
        if not self._latency_history:
            return 1000.0
        return sum(self._latency_history[-10:]) / len(self._latency_history[-10:])

    def record_latency(self, ms: float):
        self._latency_history.append(ms)
        if len(self._latency_history) > 100:
            self._latency_history = self._latency_history[-100:]

    async def health_check(self) -> bool:
        raise NotImplementedError

    async def list_models(self) -> List[str]:
        raise NotImplementedError

    async def chat(self, messages: List[Dict], model: str, **kwargs) -> str:
        raise NotImplementedError

    async def chat_stream(self, messages: List[Dict], model: str, **kwargs) -> AsyncGenerator[str, None]:
        raise NotImplementedError


class OllamaProvider(BaseProvider):
    def __init__(self, base_url: str = "http://localhost:11434"):
        super().__init__("ollama", base_url)

    async def health_check(self) -> bool:
        if not HAS_HTTPX:
            return False
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                r = await client.get(self.base_url + "/api/tags")
                self.status = ProviderStatus.HEALTHY if r.status_code == 200 else ProviderStatus.UNAVAILABLE
                return r.status_code == 200
        except Exception:
            self.status = ProviderStatus.UNAVAILABLE
            return False

    async def list_models(self) -> List[str]:
        if not HAS_HTTPX:
            return []
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(self.base_url + "/api/tags")
                return [m["name"] for m in r.json().get("models", [])]
        except Exception:
            return []

    async def chat(self, messages: List[Dict], model: str, **kwargs) -> str:
        if not HAS_HTTPX:
            raise RuntimeError("httpx not installed")
        payload = {"model": model, "messages": messages, "stream": False,
                   "options": {"temperature": kwargs.get("temperature", 0.7), "num_predict": kwargs.get("max_tokens", 4096)}}
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(self.base_url + "/api/chat", json=payload)
            return r.json().get("message", {}).get("content", "")

    async def chat_stream(self, messages: List[Dict], model: str, **kwargs) -> AsyncGenerator[str, None]:
        if not HAS_HTTPX:
            raise RuntimeError("httpx not installed")
        payload = {"model": model, "messages": messages, "stream": True,
                   "options": {"temperature": kwargs.get("temperature", 0.7), "num_predict": kwargs.get("max_tokens", 4096)}}
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", self.base_url + "/api/chat", json=payload) as resp:
                async for line in resp.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            content = data.get("message", {}).get("content", "")
                            if content:
                                yield content
                            if data.get("done"):
                                break
                        except json.JSONDecodeError:
                            continue


class LMStudioProvider(BaseProvider):
    def __init__(self, base_url: str = "http://localhost:1234/v1"):
        super().__init__("lmstudio", base_url)

    async def health_check(self) -> bool:
        if not HAS_HTTPX:
            return False
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                r = await client.get(self.base_url + "/models")
                self.status = ProviderStatus.HEALTHY if r.status_code == 200 else ProviderStatus.UNAVAILABLE
                return r.status_code == 200
        except Exception:
            self.status = ProviderStatus.UNAVAILABLE
            return False

    async def list_models(self) -> List[str]:
        if not HAS_HTTPX:
            return []
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(self.base_url + "/models")
                return [m["id"] for m in r.json().get("data", [])]
        except Exception:
            return []

    async def chat(self, messages: List[Dict], model: str, **kwargs) -> str:
        if not HAS_HTTPX:
            raise RuntimeError("httpx not installed")
        payload = {"model": model, "messages": messages, "temperature": kwargs.get("temperature", 0.7),
                   "max_tokens": kwargs.get("max_tokens", 4096), "stream": False}
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(self.base_url + "/chat/completions", json=payload)
            return r.json().get("choices", [{}])[0].get("message", {}).get("content", "")

    async def chat_stream(self, messages: List[Dict], model: str, **kwargs) -> AsyncGenerator[str, None]:
        if not HAS_HTTPX:
            raise RuntimeError("httpx not installed")
        payload = {"model": model, "messages": messages, "temperature": kwargs.get("temperature", 0.7),
                   "max_tokens": kwargs.get("max_tokens", 4096), "stream": True}
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", self.base_url + "/chat/completions", json=payload) as resp:
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            content = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue


class ModelOrchestrator:
    """
    Intelligent model routing: latency-aware, RAM-aware, context-aware,
    availability-aware, hardware-aware.
    """

    def __init__(self):
        self.providers: Dict[str, BaseProvider] = {}
        self.model_registry: Dict[str, Dict] = {}
        self._capabilities: Dict[str, ModelCapability] = {}
        self._routing_log: List[Dict] = []

    def register_provider(self, provider: BaseProvider):
        self.providers[provider.name] = provider
        print("[Models] Registered: " + provider.name + " at " + provider.base_url)

    async def discover(self) -> Dict[str, List[str]]:
        discovered = {}
        for name, provider in self.providers.items():
            try:
                start = time.time()
                healthy = await provider.health_check()
                latency = (time.time() - start) * 1000
                if healthy:
                    models = await provider.list_models()
                    discovered[name] = models
                    for m in models:
                        self._capabilities[m] = self._infer_capability(m)
                    print("[Models] " + name + ": " + str(len(models)) + " models (" + str(round(latency)) + "ms)")
                else:
                    print("[Models] " + name + ": unavailable")
            except Exception as e:
                print("[Models] " + name + ": error - " + str(e))
        return discovered

    def _infer_capability(self, model_name: str) -> ModelCapability:
        ml = model_name.lower()
        cap = ModelCapability(name=model_name)
        if "70b" in ml or "72b" in ml:
            cap.context_length = 32768; cap.vram_mb = 40000
        elif "13b" in ml:
            cap.context_length = 16384; cap.vram_mb = 16000
        elif "7b" in ml or "8b" in ml:
            cap.context_length = 8192; cap.vram_mb = 8000
        elif "3b" in ml:
            cap.context_length = 4096; cap.vram_mb = 4000
        elif "1b" in ml:
            cap.context_length = 4096; cap.vram_mb = 2000
        if "vision" in ml or "vl" in ml or "llava" in ml:
            cap.supports_vision = True
        if "instruct" in ml:
            cap.supports_tools = True
        if "1b" in ml or "3b" in ml:
            cap.speed_rating = 9; cap.quality_rating = 4
        elif "7b" in ml:
            cap.speed_rating = 6; cap.quality_rating = 7
        elif "13b" in ml:
            cap.speed_rating = 4; cap.quality_rating = 8
        elif "70b" in ml:
            cap.speed_rating = 2; cap.quality_rating = 9
        return cap

    def _get_ram_avail_mb(self) -> float:
        try:
            return psutil.virtual_memory().available / (1024 * 1024)
        except Exception:
            return 4096.0

    def _route(self, messages: List[Dict], preferred_model: str = None,
               preferred_provider: str = None, task_type: str = "general") -> RoutingDecision:
        total_tokens = sum(len(m.get("content", "").split()) for m in messages)
        context_needed = total_tokens * 2
        ram_avail = self._get_ram_avail_mb()
        cpu_pct = psutil.cpu_percent(interval=0.1) / 100.0 if hasattr(psutil, 'cpu_percent') else 0.5
        mode = config.runtime.mode
        candidates = []

        for pname, prov in self.providers.items():
            if prov.status not in (ProviderStatus.HEALTHY, ProviderStatus.UNKNOWN):
                continue
            for model_name, cap in self._capabilities.items():
                if cap.vram_mb > ram_avail * 1024 and mode == "reduced":
                    continue
                if context_needed > cap.context_length:
                    continue
                score = 1.0
                reasons = []
                avg_latency = prov.get_avg_latency_ms()
                latency_score = max(0, 1.0 - (avg_latency / 10000.0))
                score *= latency_score
                reasons.append("latency=" + str(round(avg_latency)) + "ms")
                if cap.vram_mb > 0:
                    ram_eff = min(1.0, (ram_avail * 1024) / cap.vram_mb)
                    score *= ram_eff
                    reasons.append("ram=" + str(round(ram_eff, 2)))
                if cpu_pct > 0.8:
                    score *= 0.5
                    reasons.append("high_cpu")
                if mode == "reduced":
                    score *= (cap.speed_rating / 10.0)
                elif mode == "enhanced":
                    score *= (cap.quality_rating / 10.0)
                if preferred_model and model_name == preferred_model:
                    score *= 2.0
                    reasons.append("preferred_model")
                if preferred_provider and pname == preferred_provider:
                    score *= 1.5
                    reasons.append("preferred_provider")
                if task_type in ("classify", "route") and cap.speed_rating >= 7:
                    score *= 1.3
                if task_type in ("reason", "plan") and cap.quality_rating >= 7:
                    score *= 1.3
                candidates.append((pname, model_name, score, ", ".join(reasons), avg_latency))

        candidates.sort(key=lambda c: c[2], reverse=True)
        if candidates:
            best = candidates[0]
            return RoutingDecision(provider=best[0], model=best[1], reason=best[3],
                                   estimated_latency_ms=best[4], confidence=min(1.0, best[2]))
        for pname, prov in self.providers.items():
            return RoutingDecision(provider=pname, model=(preferred_model or "default"),
                                   reason="fallback", estimated_latency_ms=1000, confidence=0.3)
        return RoutingDecision(provider="none", model="none", reason="no_providers",
                               estimated_latency_ms=0, confidence=0.0)

    async def chat(self, messages: List[Dict], model: str = None,
                   provider: str = None, task_type: str = "general", **kwargs) -> str:
        trace_id = str(uuid.uuid4())[:8]
        await event_bus.emit(Event(type=EventType.MODEL_REQUEST,
            data={"model": model, "provider": provider, "task_type": task_type, "trace_id": trace_id},
            source="orchestrator", trace_id=trace_id))

        # Get routing decision
        if not provider or provider not in self.providers:
            decision = self._route(messages, model, provider, task_type)
            provider = decision.provider
            model = decision.model
            from nexus_prime.observability.logs import logger
            logger.debug("[Router] Selected: " + provider + "/" + model + " (" + decision.reason + ")")
        else:
            decision = RoutingDecision(provider=provider, model=model or "default",
                                       reason="explicit", estimated_latency_ms=0, confidence=1.0)

        providers_to_try = []
        if provider and provider in self.providers:
            providers_to_try.append((provider, model))
        for fallback in config.fallback_models:
            fp = fallback.get("provider", "")
            if fp != provider and fp in self.providers:
                providers_to_try.append((fp, fallback.get("model", model)))

        # Deduplicate
        seen = set()
        unique = []
        for p, m in providers_to_try:
            key = p + ":" + m
            if key not in seen:
                seen.add(key)
                unique.append((p, m))
        providers_to_try = unique

        last_error = None
        for prov_name, target_model in providers_to_try:
            prov = self.providers.get(prov_name)
            if not prov:
                continue
            # Skip providers that are known to be unhealthy
            if prov.status == ProviderStatus.UNAVAILABLE:
                continue
            for attempt in range(3):
                try:
                    start = time.time()
                    result = await prov.chat(messages, target_model, **kwargs)
                    latency = (time.time() - start) * 1000
                    prov.record_latency(latency)
                    prov.status = ProviderStatus.HEALTHY
                    await event_bus.emit(Event(type=EventType.MODEL_RESPONSE,
                        data={"provider": prov_name, "model": target_model, "latency_ms": latency, "trace_id": trace_id},
                        source="orchestrator", trace_id=trace_id))
                    self._routing_log.append({"provider": prov_name, "model": target_model, "latency_ms": latency, "task_type": task_type, "timestamp": time.time()})
                    return result
                except Exception as e:
                    last_error = e
                    prov.status = ProviderStatus.DEGRADED
                    if attempt < 2:
                        await asyncio.sleep(2 ** attempt)
                    continue

        await event_bus.emit(Event(type=EventType.MODEL_ERROR,
            data={"error": str(last_error), "trace_id": trace_id},
            source="orchestrator", trace_id=trace_id))
        raise RuntimeError("All providers failed. Last error: " + str(last_error))

    async def close(self):
        for p in self.providers.values():
            await p.close()

    def get_routing_stats(self) -> Dict:
        stats = {}
        for entry in self._routing_log[-100:]:
            key = entry["provider"] + "/" + entry["model"]
            if key not in stats:
                stats[key] = {"count": 0, "avg_latency": 0, "latencies": []}
            stats[key]["count"] += 1
            stats[key]["latencies"].append(entry["latency_ms"])
        for key in stats:
            lats = stats[key]["latencies"]
            stats[key]["avg_latency"] = sum(lats) / len(lats)
            stats[key]["min_latency"] = min(lats)
            stats[key]["max_latency"] = max(lats)
            del stats[key]["latencies"]
        return stats

    def get_system_state(self) -> Dict:
        return {
            "ram_available_mb": self._get_ram_avail_mb(),
            "cpu_percent": psutil.cpu_percent(interval=0.1) if hasattr(psutil, 'cpu_percent') else 0,
            "mode": config.runtime.mode,
            "providers": {name: p.status.value for name, p in self.providers.items()},
            "models": list(self._capabilities.keys()),
        }

orchestrator = ModelOrchestrator()
