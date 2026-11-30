# Security policy

## Supported versions

| Version | Supported |
| --- | --- |
| 2.0.x | Yes |
| < 2.0 | No |

Only the latest `2.0.x` release receives fixes. If you are on an older release,
upgrade first and check whether the issue still reproduces.

## Reporting a vulnerability

**Please do not open a public issue, discussion or pull request for a security
problem.** Use GitHub's private reporting form instead:

- Open the repository's **Security** tab and click **Report a vulnerability**:
  <https://github.com/Team-Axioviva/real-time-manim/security/advisories/new>

That creates a private advisory visible only to you and the maintainers, where
we can discuss the issue, agree on a fix and coordinate disclosure.

If the form is unavailable to you, email **axioviva@gmail.com** with the same
details.

### What to include

- the affected version (`python -c "import real_time_manim; print(real_time_manim.__version__)"` or the wheel filename);
- operating system and Python version;
- GPU model and driver version (the renderer talks to Vulkan directly);
- a minimal reproduction — the smallest `Scene` subclass that triggers it, plus
  any file it loads;
- what you expected and what actually happened, with the full traceback.

Please do not attach real secrets, tokens or private media. Redact paths and
URLs that identify you.

## Scope

In scope:

- the Python API (`MLWindow`, the recorders, `FrameServer`, `FramePreview`);
- the native renderer (`vulkan_core.dll` / `vulkan_core.dylib`) and its ctypes
  binding, including memory-safety issues in the C sources under `native/`;
- the bundled ManimCE copy under `real_time_manim/manim/` where RTM changed the
  behaviour;
- packaging and release artefacts (wheels, the build workflows).

Out of scope:

- vulnerabilities in third-party dependencies — report those upstream, though a
  note to us is welcome;
- issues that require the attacker to already control the scene script (a scene
  is arbitrary Python; running untrusted scenes is equivalent to running
  untrusted code);
- crashes on unsupported GPUs or drivers without a supported Vulkan 1.2 stack.

## What to expect

- acknowledgement within **3 working days**;
- an initial assessment within **7 days**;
- a fix or a mitigation plan for confirmed issues, and credit in the advisory
  unless you ask to stay anonymous.

There is no bug bounty programme and no payment for reports.
