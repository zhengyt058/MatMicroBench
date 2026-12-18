"""Gemini CLI wrapper that skips nvm/npm install when the CLI is already present.

Harbor's stock GeminiCli.install() always runs:

    curl nvm installer && nvm install 22 && npm i -g @google/gemini-cli@...

There is no skip-if-installed probe (unlike Codex / Claude Code), so every
trial re-downloads Node tooling. This wrapper short-circuits that when
``gemini`` is already on PATH after sourcing ``~/.nvm/nvm.sh``.

Unpinned (``_version is None``, i.e. ``@latest``): any installed binary is
enough. Pinned ``--ak version=x.y.z``: skip only when the installed version
matches.
"""

from __future__ import annotations

import re
from typing import override

from harbor.agents.installed.gemini_cli import GeminiCli as HarborGeminiCli
from harbor.environments.base import BaseEnvironment


class GeminiCli(HarborGeminiCli):
    _INSTALL_CHECK_COMMAND = (
        "if [ -s ~/.nvm/nvm.sh ]; then . ~/.nvm/nvm.sh; fi; "
        "command -v gemini >/dev/null 2>&1"
    )
    _INSTALL_VERSION_COMMAND = (
        "if [ -s ~/.nvm/nvm.sh ]; then . ~/.nvm/nvm.sh; fi; "
        "gemini --version"
    )

    @override
    def get_version_command(self) -> str | None:
        return self._INSTALL_VERSION_COMMAND

    @override
    def parse_version(self, stdout: str) -> str:
        text = stdout.strip()
        match = re.search(r"(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.]+)?)", text)
        if match:
            return match.group(1)
        for line in text.splitlines():
            line = line.strip()
            if line:
                return line.lstrip("v")
        return text.lstrip("v")

    async def _installed_gemini_satisfies_version(
        self, environment: BaseEnvironment
    ) -> bool:
        if self._version is None:
            check_result = await environment.exec(command=self._INSTALL_CHECK_COMMAND)
            return check_result.return_code == 0

        version_result = await environment.exec(command=self._INSTALL_VERSION_COMMAND)
        if version_result.return_code != 0:
            return False

        installed = self.parse_version(version_result.stdout or "").lstrip("v")
        requested = str(self._version).lstrip("v")
        return installed == requested

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        if await self._installed_gemini_satisfies_version(environment):
            self.logger.info(
                "Gemini CLI is already available; skipping nvm/npm install"
            )
            # settings.json is baked into wildclawbench-ubuntu:v1.3-agents-gemini057.
            # Do not write it via heredoc here: Harbor exec_as_agent breaks multiline
            # here-docs (EOF before the delimiter → exit 2).
            return
        await super().install(environment)
