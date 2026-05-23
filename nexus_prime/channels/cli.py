"""
NEXUS PRIME - CLI Interface
Clean, human-readable output formatting.
"""
import asyncio
import json
from datetime import datetime
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.core.runtime import runtime
from nexus_prime.observability.logs import logger


class NexusCLI:
    def __init__(self):
        self.agent = OrchestrationAgent()
        self.running = True

    async def run(self):
        self._print_banner()
        while self.running:
            try:
                user_input = input("\033[96mnexus>\033[0m ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\033[90mGoodbye.\033[0m")
                break
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("\033[90mShutting down NEXUS PRIME...\033[0m")
                self.running = False
                break
            if user_input.lower() == "help":
                self._print_help()
                continue
            if user_input.lower() == "status":
                self._print_status()
                continue
            if user_input.lower() == "agents":
                self._print_agents()
                continue
            if user_input.lower().startswith("model "):
                parts = user_input.split(maxsplit=2)
                if len(parts) >= 3:
                    runtime.config.model.provider = parts[1]
                    runtime.config.model.model = parts[2]
                    print("  \033[92m[OK]\033[0m Switched to " + parts[1] + "/" + parts[2])
                continue
            if user_input.lower() == "memory":
                self._print_memory()
                continue
            if user_input.lower() == "benchmark":
                await self._run_benchmark()
                continue

            # Process through orchestration agent
            try:
                print("\033[90m  Processing...\033[0m")
                result = await self.agent.execute(user_input, {})
                self._print_result(result)
            except Exception as e:
                print("  \033[91m[ERROR]\033[0m " + str(e))

    def _print_banner(self):
        print()
        print("  \033[95m" + "=" * 50 + "\033[0m")
        print("  \033[95m  NEXUS PRIME\033[0m  \033[90mLocal AI Operating Layer\033[0m")
        print("  \033[95m" + "=" * 50 + "\033[0m")
        print("  \033[90m  v" + runtime.config.version + " | Mode: " + runtime.config.runtime.mode + "\033[0m")
        print("  \033[90m  Type 'help' for commands, 'quit' to exit\033[0m")
        print()

    def _print_help(self):
        print("""
  \033[95mNEXUS PRIME Commands:\033[0m
  \033[96m  help\033[0m        Show this help
  \033[96m  status\033[0m      System status
  \033[96m  agents\033[0m      Agent statistics
  \033[96m  memory\033[0m      Memory inspector
  \033[96m  benchmark\033[0m   Run self-benchmark
  \033[96m  model <p> <m>\033[0m  Switch provider/model
  \033[96m  quit\033[0m        Exit NEXUS PRIME

  \033[90mOr just type any task and NEXUS PRIME will process it.\033[0m
""")

    def _print_status(self):
        from nexus_prime.observability.health import health
        info = health.get_system_info()
        mem = info.get("memory", {})
        total = mem.get("MemTotal", 0)
        avail = mem.get("MemAvailable", 0)

        print("\n  \033[95mSystem Status\033[0m")
        print("  " + "-" * 40)
        print("  Runtime:    " + self._color_status(runtime.state.value))
        print("  Mode:       " + runtime.config.runtime.mode)
        print("  Model:      " + runtime.config.model.provider + "/" + runtime.config.model.model)
        print("  Platform:   " + info.get("platform", "unknown"))
        print("  Python:     " + info.get("python", "unknown"))
        print("  CPUs:       " + str(info.get("cpu_count", "unknown")))
        if total:
            pct = round((1 - avail / total) * 100)
            bar = self._progress_bar(pct)
            print("  RAM:        " + bar + " " + str(pct) + "% (" + str(avail // 1024) + "MB free)")
        print()

    def _print_agents(self):
        stats = self.agent.get_all_stats()
        print("\n  \033[95mAgent Statistics\033[0m")
        print("  " + "-" * 50)
        for name, s in stats.items():
            calls = s["calls"]
            errors = s["errors"]
            dur = s["avg_duration"]
            status = "\033[92mactive\033[0m" if errors == 0 else "\033[93m" + str(errors) + " errors\033[0m"
            print("  \033[96m" + name.ljust(18) + "\033[0m " + str(calls) + " calls | " + status + " | " + str(round(dur, 2)) + "s avg")
        print()

    def _print_memory(self):
        from nexus_prime.memory.short_term import short_term
        print("\n  \033[95mMemory Inspector\033[0m")
        print("  " + "-" * 40)
        print("  " + short_term.summarize())
        print()

    async def _run_benchmark(self):
        from nexus_prime.agents.self_improvement import self_improver
        print("\n  \033[95mRunning Benchmark...\033[0m")
        result = await self.improver.run_benchmark("cli_bench", lambda: asyncio.sleep(0.1), iterations=3)
        if result.success:
            print("  \033[92m[PASS]\033[0m " + str(round(result.duration, 3)) + "s avg | " + str(round(result.accuracy * 100)) + "% accuracy")
        else:
            print("  \033[91m[FAIL]\033[0m Benchmark failed")
        print()

    def _print_result(self, result):
        if not result.success:
            print("  \033[91m[FAILED]\033[0m " + str(result.errors))
            return

        output = result.output
        if not isinstance(output, dict):
            print("  " + str(output)[:500])
            return

        status = output.get("status", "unknown")
        confidence = output.get("confidence", 0)
        results = output.get("results", {})

        # Status line
        if status == "complete":
            icon = "\033[92m[DONE]\033[0m"
        elif status == "rejected":
            icon = "\033[91m[REJECTED]\033[0m"
        else:
            icon = "\033[93m[" + status.upper() + "]\033[0m"

        conf_bar = self._confidence_bar(confidence)
        print("\n  " + icon + " " + conf_bar + " " + str(round(confidence * 100)) + "% confidence")
        print("  " + "-" * 50)

        # Routing
        routing = results.get("routing", {})
        if routing:
            print("  \033[90mRoute:\033[0m  " + routing.get("route", "?") + " (" + routing.get("reason", "") + ")")

        # Planning
        planning = results.get("planning", {})
        if planning:
            plan = planning.get("plan", {})
            if plan:
                print("  \033[90mPlan:\033[0m   " + str(len(plan.get("steps", []))) + " steps | complexity: " + plan.get("estimated_complexity", "?"))

        # Execution — this is the MAIN output, always show it
        execution = results.get("execution", {})
        if execution:
            exec_result = execution.get("result", "")
            method = execution.get("method", "")
            exec_conf = execution.get("confidence", 0)

            print()
            if exec_result and exec_result.strip():
                # Show the actual AI response prominently
                for line in exec_result.strip().split("\n"):
                    print("  \033[97m" + line + "\033[0m")
            else:
                # Model returned empty — show helpful message
                if method == "llm":
                    print("  \033[93m[Empty response from AI model]\033[0m")
                    print("  \033[90mThe model returned no text. This can happen with certain models or short inputs.\033[0m")
                elif method == "queued":
                    print("  \033[90m(Task queued — AI backend not available)\033[0m")
                elif method == "error_fallback":
                    print("  \033[93m" + exec_result + "\033[0m")
                else:
                    print("  \033[90m(No output — method: " + method + ")\033[0m")

            if exec_conf > 0:
                print("  \033[90m[confidence: " + str(round(exec_conf * 100)) + "% | method: " + method + "]\033[0m")

        # Verification
        verification = results.get("verification", {})
        if verification:
            verified = verification.get("verified", False)
            rec = verification.get("recommendation", "")
            if verified:
                print("  \033[92m[VERIFIED]\033[0m " + rec)
            else:
                print("  \033[93m[UNVERIFIED]\033[0m " + rec)

        # Memory
        memory = results.get("memory", {})
        if memory:
            action = memory.get("action", "")
            if action:
                print("  \033[90mMemory: " + action + "\033[0m")

        # Warnings
        critique = results.get("critique", {})
        warnings = critique.get("warnings", [])
        issues = critique.get("issues", [])
        for w in warnings:
            print("  \033[93m[WARN]\033[0m " + w)
        for issue in issues:
            print("  \033[91m[BLOCKED]\033[0m " + issue)

        print("  \033[90m" + "-" * 50 + "\033[0m")
        print("  \033[90m" + str(round(result.duration, 2)) + "s | " + result.agent_name + "\033[0m\n")

    def _color_status(self, status):
        if status == "running":
            return "\033[92m" + status + "\033[0m"
        elif status == "degraded":
            return "\033[93m" + status + "\033[0m"
        else:
            return "\033[91m" + status + "\033[0m"

    def _progress_bar(self, pct, width=20):
        filled = int(width * pct / 100)
        bar = "\033[92m" + "█" * filled + "\033[90m" + "░" * (width - filled) + "\033[0m"
        return bar

    def _confidence_bar(self, conf, width=10):
        pct = int(conf * 100)
        filled = int(width * conf)
        if conf >= 0.7:
            color = "\033[92m"
        elif conf >= 0.4:
            color = "\033[93m"
        else:
            color = "\033[91m"
        return color + "█" * filled + "\033[90m░" * (width - filled) + "\033[0m"
