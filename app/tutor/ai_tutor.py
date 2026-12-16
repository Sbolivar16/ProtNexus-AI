"""Multi-provider Real-Time AI Tutor (Gemini, OpenAI, Ollama) with seamless heuristic fallback."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests

from app.tutor.action_executor import extract_actions_from_message
from app.tutor.context_builder import build_llm_system_prompt, normalize_context, suggested_quick_prompts
from app.tutor.rule_tutor import RuleTutor


class AITutorService:
    """Unified interface for contextual AI tutoring across cloud/local LLMs and offline mode."""

    def __init__(self) -> None:
        self.rule_tutor = RuleTutor()

    def chat(
        self,
        message: str,
        raw_context: Dict[str, Any],
        mode: str = "chat",
        provider: str = "auto",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        ollama_url: str = "http://localhost:11434",
        history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        ctx = normalize_context(raw_context)
        actions = extract_actions_from_message(message, ctx) if mode == "chat" else []

        resolved_provider = self._resolve_provider(provider, api_key)
        if resolved_provider == "heuristic":
            if mode == "explain":
                return self.rule_tutor.explain_current_view(ctx)
            return self.rule_tutor.answer_question(message, ctx)

        system_prompt = build_llm_system_prompt(ctx)
        user_prompt = message
        if mode == "explain":
            user_prompt = (
                "Explica claramente el gráfico y los datos exactos que estoy viendo ahora en pantalla, adaptado a mi nivel."
                if ctx["language"] == "es"
                else "Clearly explain the exact chart and metrics I am looking at right now, adapted to my level."
            )

        try:
            if resolved_provider == "gemini":
                key = api_key or os.getenv("GEMINI_API_KEY", "")
                reply_text = self._call_gemini(system_prompt, user_prompt, key, model or "gemini-2.5-flash", history)
            elif resolved_provider == "openai":
                key = api_key or os.getenv("OPENAI_API_KEY", "")
                reply_text = self._call_openai(system_prompt, user_prompt, key, model or "gpt-4o-mini", history)
            elif resolved_provider == "ollama":
                reply_text = self._call_ollama(system_prompt, user_prompt, model or "llama3.1", ollama_url, history)
            else:
                raise RuntimeError("Unsupported provider")

            return {
                "reply": reply_text,
                "provider_used": resolved_provider,
                "actions": actions,
                "quick_prompts": suggested_quick_prompts(ctx),
            }
        except Exception as exc:
            # Graceful fallback to offline heuristic tutor with transparent note
            fallback = (
                self.rule_tutor.explain_current_view(ctx)
                if mode == "explain"
                else self.rule_tutor.answer_question(message, ctx)
            )
            note = (
                f"\n\n*(Nota: no se pudo contactar al proveedor `{resolved_provider}` [{type(exc).__name__}], respondiendo con el Tutor Bioinformático Local).* "
                if ctx["language"] == "es"
                else f"\n\n*(Note: could not reach `{resolved_provider}` [{type(exc).__name__}], answered via Offline Bioinformatics Tutor).* "
            )
            fallback["reply"] = fallback["reply"] + note
            fallback["fallback_reason"] = str(exc)[:180]
            return fallback

    def quiz(self, raw_context: Dict[str, Any]) -> Dict[str, Any]:
        ctx = normalize_context(raw_context)
        return self.rule_tutor.generate_socratic_quiz(ctx)

    @staticmethod
    def _resolve_provider(provider: str, api_key: Optional[str]) -> str:
        p = (provider or "auto").lower().strip()
        if p == "heuristic":
            return "heuristic"
        if p == "gemini":
            return "gemini" if (api_key or os.getenv("GEMINI_API_KEY")) else "heuristic"
        if p == "openai":
            return "openai" if (api_key or os.getenv("OPENAI_API_KEY")) else "heuristic"
        if p == "ollama":
            return "ollama"
        # Auto mode
        if api_key or os.getenv("GEMINI_API_KEY"):
            return "gemini"
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        return "heuristic"

    @staticmethod
    def _call_gemini(
        system_prompt: str,
        user_prompt: str,
        api_key: str,
        model: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        contents: List[Dict[str, Any]] = []
        for turn in (history or [])[-6:]:
            role = "model" if turn.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": str(turn.get("content", ""))}]})
        contents.append({"role": "user", "parts": [{"text": user_prompt}]})

        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.35, "maxOutputTokens": 900},
        }
        resp = requests.post(url, params={"key": api_key}, json=payload, timeout=25)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError("Empty Gemini response")
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts).strip()

    @staticmethod
    def _call_openai(
        system_prompt: str,
        user_prompt: str,
        api_key: str,
        model: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}]
        for turn in (history or [])[-6:]:
            messages.append({"role": turn.get("role", "user"), "content": str(turn.get("content", ""))})
        messages.append({"role": "user", "content": user_prompt})

        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "temperature": 0.35, "max_tokens": 900},
            timeout=25,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()

    @staticmethod
    def _call_ollama(
        system_prompt: str,
        user_prompt: str,
        model: str,
        base_url: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}]
        for turn in (history or [])[-6:]:
            messages.append({"role": turn.get("role", "user"), "content": str(turn.get("content", ""))})
        messages.append({"role": "user", "content": user_prompt})

        resp = requests.post(
            f"{base_url.rstrip('/')}/api/chat",
            json={"model": model, "messages": messages, "stream": False},
            timeout=35,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("message", {}).get("content", "").strip()
