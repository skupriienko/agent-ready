from __future__ import annotations

import hashlib

from agent_ready import scan_bundle


def test_agent_skills_sha256_mismatch_is_caught() -> None:
    skill_md = "# Test Skill\n"
    wrong_digest = "0" * 64
    rep = scan_bundle(
        {
            "/.well-known/agent-skills/test/SKILL.md": skill_md,
            "/.well-known/agent-skills/index.json": (
                '{"skills": [{"name": "test", "url": "/.well-known/agent-skills/test/SKILL.md", '
                f'"sha256": "{wrong_digest}"' + "}]}"
            ),
        }
    )
    by_id = {p.pillar_id: p for p in rep.pillars}
    assert by_id["agent-skills-v020"].status == "fail"
    assert by_id["agent-skills-v020"].points == 2

    good_digest = hashlib.sha256(skill_md.encode("utf-8")).hexdigest()
    rep_ok = scan_bundle(
        {
            "/.well-known/agent-skills/test/SKILL.md": skill_md,
            "/.well-known/agent-skills/index.json": (
                '{"skills": [{"name": "test", "url": "/.well-known/agent-skills/test/SKILL.md", '
                f'"sha256": "{good_digest}"' + "}]}"
            ),
        }
    )
    by_id_ok = {p.pillar_id: p for p in rep_ok.pillars}
    assert by_id_ok["agent-skills-v020"].status == "pass"
    assert by_id_ok["agent-skills-v020"].points == 8
