#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import cot_rule_extractor as cot
import llm
import scasp_feedback_loop as feedback
import symbolic_legal_verifier as verifier