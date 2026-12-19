"""Combine the shared writing lessons and the QARL-specific chapters."""
from pathlib import Path
import re


def sections(path):
    content = path.read_text(encoding="utf-8")
    groups = re.split(r"(?m)^# (?:\d+  )?", content)[1:]
    return [group.strip().split("\n", 1) for group in groups]


def handbook(folder, skills, run, typeset):
    run(folder, "pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
        "-halt-on-error", skills / "paper-figures/assets/apparatus.tex")
    run(folder, "xelatex", "-no-shell-escape", "-interaction=nonstopmode",
        "-halt-on-error", skills / "qarl/assets/network-ko.tex")
    lessons = sections(skills / "paper-workflow/references/handbook.md")
    intro, layout, end = sections(skills.parent / "docs/guide-ko.md")
    if len(lessons) != 7 or "## 새 작업공간에서 시작하기" not in lessons[-1][1]:
        raise ValueError("Check the chapter order of the source handbook")
    lessons[-1][1] = (lessons[-1][1].split("## 새 작업공간에서 시작하기")[0]
                      + "## " + end[0] + "\n" + end[1])
    chapters = [intro, *lessons[:6], layout, lessons[-1]]
    plates = {
        "세 지점 복구 모형": ("160", "network-ko.pdf"),
        "그림 1 생성 코드": ("152", "study/joint.pdf"),
        "그림 2의 TikZ 원본": ("160", "apparatus.pdf"),
    }
    chunks = []
    for i, (title, body) in enumerate(chapters, 1):
        for name, (width, path) in plates.items():
            if "[" + name + "]" in body:
                image = (r"\noindent\hfill\includegraphics[width=" + width
                         + "mm]{" + path + r"}\hfill\mbox{}")
                body = re.sub(r"(?m)^\[" + re.escape(name) + r"\].*$", lambda m: image, body)
        body = re.sub(r"(?m)^## (.+)$", r"\\topic{\1}", body)
        (folder / "section.md").write_text(body, encoding="utf-8")
        section = run(folder, "pandoc", "section.md", "-f", "markdown+raw_tex+tex_math_dollars",
                      "-t", "latex", "--wrap=none")
        chunks.append(r"\chaptertitle{" + f"{i:02d}" + "}{" + title + "}\n" + section)
    pages = "\n\\clearpage\n".join(chunks)
    if pages.count(r"\includegraphics") != 3:
        raise ValueError("Check figure links in the handbook")
    preamble = Path(__file__).with_suffix(".tex").read_text(encoding="utf-8")
    (folder / "QARL-guide-ko.tex").write_text(preamble + pages + r"\end{document}", encoding="utf-8")
    typeset(folder, "xelatex", "QARL-guide-ko", len(chapters))
    print("Korean guide ready for visual review:", folder / "QARL-guide-ko.pdf")
