# gen-academy

## Python setup

This project currently targets Python 3.15 (`.python-version`). On Windows ARM64,
`tiktoken` may not have a compatible prebuilt wheel. The simplest workaround is
to use an x64 Python interpreter under Windows emulation, which can use the x64
wheel. Install x64 Python 3.15, then recreate the environment explicitly with
that interpreter:

```powershell
uv venv --python <path-to-x64-python.exe> --clear
uv add --python <path-to-x64-python.exe> langchain-openai
```

Alternatively, build on ARM64 by installing the Rust toolchain and Visual Studio
C++ Build Tools with the MSVC compiler and Windows SDK, then restarting the
terminal before running `uv add langchain-openai`.
