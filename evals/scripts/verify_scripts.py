#!/usr/bin/env python3
"""Deterministic verification suite for codebase-memory-guide scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_DIR / "skills" / "codebase-memory-guide" / "scripts"


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, capture_output=True, check=False)


def test_validate_scope() -> None:
    script = str(SCRIPTS_DIR / "validate_scope.py")

    # 1. 单场景与合法 scope（audit 默认推导出 auditor tier；scout 默认推导出 scout tier）
    res = run([sys.executable, script, "--scenario", "audit", "--repo", str(REPO_DIR), "--scope", "skills"])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["scenarios"] == ["audit"]
    assert data["tier"] == "auditor"
    assert data["is_multi_scenario"] is False

    res_scout = run([sys.executable, script, "--scenario", "scout", "--repo", str(REPO_DIR)])
    assert res_scout.returncode == 0, res_scout.stderr
    assert json.loads(res_scout.stdout)["tier"] == "scout"

    # 2. 多场景 / full 自动启用 parallel
    res = run([sys.executable, script, "--scenario", "full", "--repo", str(REPO_DIR), "--solo", "--fail-on-p0"])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert len(data["scenarios"]) == 7
    assert data["is_multi_scenario"] is True
    assert data["parallel"] is True
    assert data["solo"] is True

    # 3. 非法 scenario -> exit 2 且列出合法值
    res = run([sys.executable, script, "--scenario", "nonexistent", "--repo", str(REPO_DIR)])
    assert res.returncode == 2
    assert "Valid scenarios:" in res.stderr

    # 4. 不存在的 scope 与仓库越界 scope -> exit 2
    res = run([sys.executable, script, "--scenario", "scout", "--repo", str(REPO_DIR), "--scope", "does-not-exist"])
    assert res.returncode == 2
    res_escape = run([sys.executable, script, "--scenario", "scout", "--repo", str(REPO_DIR / "evals"), "--scope", "../README.md"])
    assert res_escape.returncode == 2
    assert "escapes repository root" in res_escape.stderr

    # 5. arch,full 混写展开与去重
    res_mix = run([sys.executable, script, "--scenario", "arch,full", "--repo", str(REPO_DIR)])
    assert res_mix.returncode == 0, res_mix.stderr
    assert len(json.loads(res_mix.stdout)["scenarios"]) == 7


def test_scan_literals() -> None:
    script = str(SCRIPTS_DIR / "scan_literals.py")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        (tmp_path / "app.ts").write_text(
            '// https://ignored-comment.org/docs\n'
            'const svgNs = "http://www.w3.org/2000/svg";\n'
            'const url = "https://api.service.internal/v1";\n'
            'const port = "http://localhost:18765";\n'
            'const k = process.env.SECRET_TOKEN;\n'
            'const label = "text_zh";\n',
            encoding="utf-8",
        )
        (tmp_path / "app.test.ts").write_text(
            'const testUrl = "https://mock.test.internal/x";\n',
            encoding="utf-8",
        )
        (tmp_path / "style.css").write_text(
            ".btn { color: #ff00aa; background: var(--bg-primary); }\n",
            encoding="utf-8",
        )
        (tmp_path / "bin.py").write_bytes(b"\x00\x01\x02binary")

        res = run([sys.executable, script, str(tmp_path)])
        assert res.returncode == 0, res.stderr
        data = json.loads(res.stdout)
        assert data["scanned_files"] == 2
        assert data["skipped_binary"] == 1
        assert data["skipped_tests"] == 1
        assert data["counts"]["hardcoded_url"] == 1
        assert data["counts"]["hardcoded_localhost_port"] == 1
        assert data["counts"]["env_lookup"] == 1
        assert data["counts"]["mixed_i18n_keys"] == 1
        assert data["counts"]["hardcoded_hex_color"] == 1
        assert data["counts"]["css_var_usage"] == 1
        assert len(data["top_string_heavy_files"]) >= 1
        assert data["top_string_heavy_files"][0]["file"].endswith("app.ts")

    res = run([sys.executable, script, "/nonexistent/path/xyz"])
    assert res.returncode == 2


def test_score_and_gate() -> None:
    script = str(SCRIPTS_DIR / "score_and_gate.py")

    # 通过基线
    res = run([sys.executable, script, "--p0", "0", "--p1", "1", "--p2", "2", "--solo", "--pass-threshold", "75", "--fail-on-p0"])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["overall"] == 88
    assert data["gate_passed"] is True

    # 大量 P2 扣分封顶（49 个 P2 最多扣 20 分，不把无 P0/P1 仓库压成 0 分）
    res_p2 = run([sys.executable, script, "--p0", "0", "--p1", "0", "--p2", "49", "--coverage-gaps", "1", "--solo"])
    assert res_p2.returncode == 0, res_p2.stderr
    p2_data = json.loads(res_p2.stdout)
    assert p2_data["overall"] == 75
    assert p2_data["penalty_breakdown"]["p2_penalty"] == 20
    assert p2_data["gate_passed"] is True

    # P0 阻断 -> solo exit 1
    res = run([sys.executable, script, "--p0", "1", "--p1", "0", "--solo", "--pass-threshold", "75", "--fail-on-p0"])
    assert res.returncode == 1
    data = json.loads(res.stdout)
    assert data["gate_passed"] is False

    # 负数参数 -> exit 2
    res = run([sys.executable, script, "--p0", "-1"])
    assert res.returncode == 2


def test_validate_report() -> None:
    script = str(SCRIPTS_DIR / "validate_report.py")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        good_md = tmp_path / "report.md"
        good_md.write_text(
            "# Report\n\nBody\n\nCBM-REVIEW-SUMMARY\n"
            "Project: demo | Scenario: audit | P0: 0 | Coverage gaps: 0 | Actions: 1 | Generated: 2026-12-16T00:00:00Z\n",
            encoding="utf-8",
        )
        good_json = tmp_path / "report.json"
        good_json.write_text(
            json.dumps({
                "project": "demo",
                "scenario": "audit",
                "tier": "auditor",
                "coverage_gaps": [],
                "counts": {"p0": 0, "p1": 0, "p2": 0},
                "findings": [],
                "next_steps": [],
            }),
            encoding="utf-8",
        )
        res = run([sys.executable, script, str(good_md), "--format", "full", "--json-file", str(good_json)])
        assert res.returncode == 0, res.stderr

        # handoff 模式不允许带 CBM-REVIEW-SUMMARY
        res = run([sys.executable, script, str(good_md), "--format", "handoff"])
        assert res.returncode == 1

        # 缺失 summary 块 -> exit 1
        bad_md = tmp_path / "bad.md"
        bad_md.write_text("# Incomplete\n", encoding="utf-8")
        res = run([sys.executable, script, str(bad_md), "--format", "summary"])
        assert res.returncode == 1


def test_check_preflight() -> None:
    script = str(SCRIPTS_DIR / "check_preflight.py")

    # 1. 在真实 Git 仓库运行（含向上回溯父工作区 .mcp.json）
    res = run([sys.executable, script, "--repo", str(REPO_DIR)])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["git_and_fs"]["is_git"] is True
    assert data["git_and_fs"]["repo_latest_at"] is not None
    assert data["mcp"]["configured"] is True, f"expected parent .mcp.json detection: {data['mcp']}"

    # 1b. 显式验证子目录继承父目录 .mcp.json、.vscode/mcp.json 与 --exclude-dir 过滤脏文件
    with tempfile.TemporaryDirectory() as tmp:
        parent = Path(tmp)
        sub = parent / "nested" / "subrepo"
        (sub / ".vscode").mkdir(parents=True)
        (parent / ".mcp.json").write_text('{"mcpServers":{"codebase-memory-mcp":{}}}', encoding="utf-8")
        (sub / ".vscode" / "mcp.json").write_text('{"servers":{"codebase-memory-mcp":{}}}', encoding="utf-8")
        res = run([sys.executable, script, "--repo", str(sub)])
        assert res.returncode == 0, res.stderr
        sub_data = json.loads(res.stdout)
        assert sub_data["mcp"]["configured"] is True
        assert str(parent / ".mcp.json") in sub_data["mcp"]["config_paths"]
        assert str(sub / ".vscode" / "mcp.json") in sub_data["mcp"]["config_paths"]

        # 模拟含未索引目录脏文件的 git 仓库，验证 --exclude-dir 过滤
        git_repo = parent / "git_excl"
        git_repo.mkdir()
        run(["git", "-C", str(git_repo), "init", "-q"])
        run(["git", "-C", str(git_repo), "config", "user.email", "test@example.com"])
        run(["git", "-C", str(git_repo), "config", "user.name", "Test"])
        (git_repo / "app.py").write_text("print(1)\n", encoding="utf-8")
        run(["git", "-C", str(git_repo), "add", "app.py"])
        run(["git", "-C", str(git_repo), "commit", "-q", "-m", "init"])
        (git_repo / "evals" / "fixtures").mkdir(parents=True)
        (git_repo / "evals" / "fixtures" / "dirty.py").write_text("x = 1\n", encoding="utf-8")
        res_excl = run([
            sys.executable, script, "--repo", str(git_repo),
            "--exclude-dir", "evals/fixtures",
        ])
        assert res_excl.returncode == 0, res_excl.stderr
        excl_data = json.loads(res_excl.stdout)
        assert excl_data["git_and_fs"]["dirty_file_count"] == 0
        assert excl_data["git_and_fs"]["skipped_dirty_count"] == 1

    # 2. 索引过期判定（indexed_at 早于仓库时间且 watch=false）
    res = run([
        sys.executable, script, "--repo", str(REPO_DIR),
        "--indexed-at", "2020-01-01T00:00:00Z", "--watch", "false",
    ])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["index_check"]["freshness"] == "stale"
    assert data["index_check"]["needs_refresh"] is True

    # 3. 索引最新判定（未来时间戳）
    res = run([
        sys.executable, script, "--repo", str(REPO_DIR),
        "--indexed-at", "2099-01-01T00:00:00Z", "--watch", "false",
    ])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["index_check"]["freshness"] == "fresh"
    assert data["index_check"]["needs_refresh"] is False

    # 4. 非 Git 目录兜底与 MCP 配置检测
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        (tmp_path / ".mcp.json").write_text('{"mcpServers":{"codebase-memory-mcp":{}}}', encoding="utf-8")
        (tmp_path / "main.py").write_text("print(1)\n", encoding="utf-8")
        res = run([sys.executable, script, "--repo", str(tmp_path)])
        assert res.returncode == 0, res.stderr
        data = json.loads(res.stdout)
        assert data["mcp"]["configured"] is True
        assert data["git_and_fs"]["is_git"] is False
        assert data["git_and_fs"]["repo_latest_at"] is not None

    # 5. 不存在的目录 -> exit 2
    res = run([sys.executable, script, "--repo", "/nonexistent/repo/xyz"])
    assert res.returncode == 2


def test_fixtures_integration() -> None:
    fixtures_dir = REPO_DIR / "evals" / "fixtures"
    clean_repo = fixtures_dir / "clean-repo"
    defect_repo = fixtures_dir / "defect-repo"
    bad_reports = fixtures_dir / "bad-reports"

    # clean-repo preflight & literal scan
    res = run([sys.executable, str(SCRIPTS_DIR / "check_preflight.py"), "--repo", str(clean_repo)])
    assert res.returncode == 0, res.stderr
    assert json.loads(res.stdout)["mcp"]["configured"] is True

    res = run([sys.executable, str(SCRIPTS_DIR / "scan_literals.py"), str(clean_repo)])
    assert res.returncode == 0, res.stderr
    clean_counts = json.loads(res.stdout)["counts"]
    assert clean_counts["hardcoded_url"] == 0
    assert clean_counts["hardcoded_hex_color"] == 0

    # defect-repo literal scan + binary skip
    res = run([sys.executable, str(SCRIPTS_DIR / "scan_literals.py"), str(defect_repo)])
    assert res.returncode == 0, res.stderr
    defect_data = json.loads(res.stdout)
    assert defect_data["skipped_binary"] >= 1
    assert defect_data["counts"]["hardcoded_url"] >= 1
    assert defect_data["counts"]["hardcoded_localhost_port"] >= 1
    assert defect_data["counts"]["mixed_i18n_keys"] >= 1
    assert defect_data["counts"]["hardcoded_hex_color"] >= 2

    # bad-reports validation contracts
    res = run([sys.executable, str(SCRIPTS_DIR / "validate_report.py"), str(bad_reports / "missing-summary.md")])
    assert res.returncode == 1
    res = run([
        sys.executable, str(SCRIPTS_DIR / "validate_report.py"),
        str(bad_reports / "handoff-with-summary.md"), "--format", "handoff",
    ])
    assert res.returncode == 1
    res = run([
        sys.executable, str(SCRIPTS_DIR / "validate_report.py"),
        str(bad_reports / "valid-report.md"),
        "--format", "full",
        "--json-file", str(bad_reports / "valid-report.json"),
    ])
    assert res.returncode == 0, res.stderr


def test_scan_ui_elements() -> None:
    script = str(SCRIPTS_DIR / "scan_ui_elements.py")
    frontend = REPO_DIR / "evals" / "fixtures" / "defect-repo" / "src" / "frontend"
    res = run([sys.executable, script, str(frontend)])
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    assert data["scanned_files"] == 1
    assert data["total_elements"] == 6
    assert data["interactive_total"] == 3
    assert data["a11y_label_gaps"] == 1
    assert data["non_button_async_gaps"] == 2
    cats = data["categories"]
    assert cats["no_interaction_hidden_or_disabled"] == 1
    assert cats["no_interaction_conditional"] == 1
    assert cats["no_interaction_visible_static"] == 1
    assert cats["interactive_no_api_ref"] == 1
    assert cats["interactive_with_api_ref"] == 1
    assert cats["interactive_potential_bug"] == 1
    assert data["runtime_verification_required"] is True

    res_missing = run([sys.executable, script, "/nonexistent/ui/dir"])
    assert res_missing.returncode == 2

    # 覆盖 JSX `=>` 箭头属性、<Button asChild>、<Link to=...>、type="submit" 与 async 未绑定 disabled
    with tempfile.TemporaryDirectory() as tmp:
        tsx = Path(tmp) / "CustomUi.tsx"
        tsx.write_text(
            'const removeRule = async (id: string) => fetch("/api/rules/" + id);\n'
            'export function Panel({ pending }: { pending: boolean }) {\n'
            '  return (\n'
            '    <div>\n'
            '      <Button asChild size="sm"><Link to="/home">Home</Link></Button>\n'
            '      <Button type="submit" disabled={pending}>Save</Button>\n'
            '      <Button onClick={() => void removeRule("1")}>Delete</Button>\n'
            '    </div>\n'
            '  );\n'
            '}\n',
            encoding="utf-8",
        )
        res_jsx = run([sys.executable, script, str(tsx)])
        assert res_jsx.returncode == 0, res_jsx.stderr
        jsx_data = json.loads(res_jsx.stdout)
        assert jsx_data["total_elements"] == 4
        assert jsx_data["interactive_total"] == 4
        assert jsx_data["async_guard_missing_gaps"] == 1
        els = jsx_data["elements"]
        assert els[2]["handler_name"] is None or els[2]["has_handler"] is True
        assert els[3]["handler_name"] == "removeRule"
        assert els[3]["async_guard_missing"] is True

    # 覆盖表单输入控件扫描（--include-inputs 与 --inputs-only），不破坏默认按钮扫描统计
    forms_dir = REPO_DIR / "evals" / "fixtures" / "defect-repo" / "src" / "forms"
    res_default = run([sys.executable, script, str(forms_dir)])
    assert res_default.returncode == 0, res_default.stderr
    default_data = json.loads(res_default.stdout)
    assert default_data["total_elements"] == 0
    assert default_data["detected_input_tags"] == 5
    assert "form_controls" not in default_data

    res_inputs = run([sys.executable, script, str(forms_dir), "--include-inputs"])
    assert res_inputs.returncode == 0, res_inputs.stderr
    fc = json.loads(res_inputs.stdout)["form_controls"]
    assert fc["total_inputs"] == 5
    assert fc["interactive_inputs"] == 4
    assert fc["missing_label_gaps"] == 2
    assert fc["placeholder_only_gaps"] == 2
    assert fc["finite_set_select_candidates"] == 1
    assert fc["validation_or_error_gaps"] == 2
    assert fc["categories"]["hidden_or_disabled"] == 1
    assert fc["categories"]["bound_with_constraints"] == 2
    assert fc["categories"]["bound_no_validation"] == 2

    # 回归：动作类/选择类 input 不误报，name 不算绑定，字段名 role 不算有限枚举候选，role=textbox 口径一致
    with tempfile.TemporaryDirectory() as tmp:
        tsx = Path(tmp) / "Controls.tsx"
        tsx.write_text(
            'export const X = () => (<form>\n'
            '<input type="submit" value="Go" />\n'
            '<input type="checkbox" name="agree" onChange={f} />\n'
            '<input name="role" aria-label="Role" value={r} onChange={f} />\n'
            '<input type="text" name="q" />\n'
            '<div role="textbox" />\n'
            '</form>);\n',
            encoding="utf-8",
        )
        plain = json.loads(run([sys.executable, script, str(tsx)]).stdout)
        assert plain["detected_input_tags"] == 5
        ctl = json.loads(run([sys.executable, script, str(tsx), "--include-inputs"]).stdout)["form_controls"]
        assert ctl["total_inputs"] == 5
        assert ctl["interactive_inputs"] == 4
        assert ctl["categories"]["non_text_control"] == 1
        assert ctl["categories"]["uncontrolled_or_unbound"] == 2
        assert ctl["categories"]["bound_no_validation"] == 2
        assert ctl["finite_set_select_candidates"] == 0
        assert ctl["missing_label_gaps"] == 3
        assert ctl["validation_or_error_gaps"] == 2

    # 回归：跨行包裹式 <label>、跨行条件渲染 {cond && ( 和 >60 行函数尾部 fetch
    with tempfile.TemporaryDirectory() as tmp:
        tsx = Path(tmp) / "Multiline.tsx"
        filler = "\n".join(f"  const step{i} = '{i}';" for i in range(70))
        tsx.write_text(
            "const longSubmit = async () => {\n"
            f"{filler}\n"
            '  return fetch("/api/long");\n'
            "};\n"
            "export const M = ({ ok }: { ok: boolean }) => (\n"
            "  <div>\n"
            "    {ok && (\n"
            '      <button type="button">Conditional</button>\n'
            "    )}\n"
            '    <button type="button" onClick={longSubmit}>Submit</button>\n'
            "    <label>\n"
            "      <span>Email</span>\n"
            '      <input type="email" name="email" value="" onChange={() => {}} />\n'
            "    </label>\n"
            "  </div>\n"
            ");\n",
            encoding="utf-8",
        )
        m_data = json.loads(run([sys.executable, script, str(tsx), "--include-inputs"]).stdout)
        assert m_data["categories"]["no_interaction_conditional"] == 1
        assert m_data["async_guard_missing_gaps"] == 1
        assert m_data["form_controls"]["missing_label_gaps"] == 0


def test_triage_prompt() -> None:
    script = str(SCRIPTS_DIR / "triage_prompt.py")

    def triage(prompt: str) -> dict:
        res = run([sys.executable, script, "--prompt", prompt])
        assert res.returncode == 0, res.stderr
        return json.loads(res.stdout)

    assert triage("/codebase-memory-guide audit src/ --solo")["route"] == "explicit_cli"
    flag_first = triage("/codebase-memory-guide --scope src/ coverage")
    assert flag_first["route"] == "explicit_cli" and flag_first["scenarios"] == ["coverage"] and flag_first["has_scope"] is True
    assert triage("coverage,trace --scope src")["scenarios"] == ["coverage", "trace"]
    assert triage("审查 docs/adr/0001-gateway.md 这份 ADR 的逻辑漏洞、缺失章节、冗余和格式问题")["route"] == "md_review"
    assert triage("检查 docs/api.md 里接口字段和后端 DTO 逻辑漏洞")["route"] == "agent_triage"
    assert triage("核对 README 里的模块和端口声明是否和代码一致")["route"] == "agent_triage"
    vague = triage("扫描 输入框")
    assert vague["route"] == "agent_triage" and vague["has_scope"] is False
    solo_vague = triage('/codebase-memory-guide "扫描 输入框" --solo')
    assert solo_vague["solo"] is True and solo_vague["solo_missing_scenario"] is True
    assert run([sys.executable, script, "--prompt", "  "]).returncode == 2


def main() -> int:
    tests = [
        ("validate_scope", test_validate_scope),
        ("check_preflight", test_check_preflight),
        ("scan_literals", test_scan_literals),
        ("scan_ui_elements", test_scan_ui_elements),
        ("score_and_gate", test_score_and_gate),
        ("validate_report", test_validate_report),
        ("fixtures_integration", test_fixtures_integration),
        ("triage_prompt", test_triage_prompt),
    ]
    for name, fn in tests:
        fn()
        print(f"PASS {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
