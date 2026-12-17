# Easy for PPT v2.0.0-alpha.1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Compare the existing page 4 against two editable alternatives with identical copy and a blind review.
**Architecture:** A standalone lab checks each one-page candidate against approved text before rendering. An independent example producer generates input. Keep review decisions separate from structural checks.
**Tech Stack:** Python, LibreOffice, Poppler, PptxGenJS.

- [ ] Test and implement skills/easy-for-ppt/scripts/design_lab.py. Require 2–5 single-slide files, one approved text file, identical page dimensions and an unused output path. Reject changed copy and duplicate renders. Run python3 -B -m unittest discover -s skills/easy-for-ppt/scripts.
- [ ] Generate native variants with examples/design-lab/build.cjs and compare with the showcase page in the same renderer. Preserve all five header/footer fields and three five-field stages, 16:9 and navy palette.
- [ ] Inspect all PNGs, repair actual issues, rerun, document the preference and limitations. Wire into SKILL.md and test npm run test:native. Keep main and installed skills unchanged.
