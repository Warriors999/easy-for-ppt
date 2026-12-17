# Easy for PPT v2.0.0-alpha.1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Compare the existing page 4 against two editable alternatives with identical copy and a blind review.
**Architecture:** A standalone lab checks each one-page candidate against approved text before rendering. An independent example producer generates input. Keep review decisions separate from structural checks.
**Tech Stack:** Python, LibreOffice, Poppler, PptxGenJS.

- [x] Test and implement skills/easy-for-ppt/scripts/design_lab.py. Require 2–5 single-slide files, one approved text file, identical page dimensions and an unused output path. Reject changed copy and duplicate renders. Run python3 -B -m unittest discover -s skills/easy-for-ppt/scripts.
- [x] Generate native variants with examples/design-lab/build.cjs and compare with the showcase page in the same renderer. Preserve all five header/footer fields and three five-field stages, 16:9 and navy palette.
- [x] Inspect all PNGs, repair actual issues, rerun, document the preference and limitations. Wire into SKILL.md and test npm run test:native. Keep main and installed skills unchanged.

## Trial record · 2026-12-17

The original repository showcase is a historical baseline, not a fresh v1.2 generation. Compare only the same 20 text fields on the same wide canvas. This local instructional example uses the project's November visual guide and showcase conventions for screen review. No venue or projector has been specified.

The first macOS headless export lost Chinese glyphs despite successful XML checks. The example now provides a process-local fontconfig file when none is set. The corrected diagram PDF contained STHeitiSC-Medium. All three final 1440 × 810 renders showed complete Chinese labels and unclipped text. For explaining transformation I prefer the diagram because the outline, notes and page remain recognizable before reading the labels. For locating an action, the rows offer a faster common axis. These are design judgments, not votes. The next independent Chinese run should repeat the glyph check. PowerPoint and WPS save/reopen and slideshow remain untested.
