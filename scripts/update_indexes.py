import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DATE_SOURCES = {"首发", "据报道", "公开传播", "至迟", "待核"}
READING_STATES = {"作者全文", "全文镜像", "音视频", "节选", "报道"}


@dataclass(frozen=True)
class Article:
    filename: str
    title: str
    companies: tuple[str, ...]
    business: str
    sort_date: str
    date_source: str
    status: str
    reading: str

    @property
    def date_label(self) -> str:
        if self.date_source == "至迟":
            return f"至迟 {self.sort_date}"
        if self.date_source in {"首发", "待核"}:
            return self.sort_date
        return f"{self.sort_date}（{self.date_source}）"


def load_article(path: Path) -> Article:
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    if not lines or not lines[0].startswith("# ") or not re.fullmatch(r"[a-z0-9-]+\.md", path.name):
        raise ValueError(f"{path.name} 缺少一级标题或文件名不符合规则")
    fields = dict(re.findall(r"^\| ([^|]+?) \| (.*?) \|$", content, re.M))
    try:
        companies, _, business = fields["企业及业务"].partition(" · ")
        sort_date = fields["索引日期"]
        date_source = fields["日期依据"]
        status = fields["分类"]
        reading = fields["全文或存档状态"]
        if sort_date != "待核" and date.fromisoformat(sort_date).isoformat() != sort_date:
            raise ValueError("索引日期须为 YYYY-MM-DD")
        if date_source not in DATE_SOURCES or (date_source == "待核") != (sort_date == "待核"):
            raise ValueError("日期依据与索引日期不符")
        if status not in {"已收录", "待核实"} or reading not in READING_STATES or not companies:
            raise ValueError("企业、分类或全文状态有误")
        if "https://" not in content and "http://" not in content:
            raise ValueError("缺少公开来源链接")
    except (KeyError, ValueError) as error:
        raise ValueError(f"{path.name} 的记录有误。{error}") from error
    return Article(path.name, lines[0][2:], tuple(companies.split("、")), business, sort_date, date_source, status, reading)


def escape_cell(value: str) -> str:
    return value.replace("|", r"\|")


def article_table(articles: list[Article], prefix: str, by_company: bool = False) -> list[str]:
    heading = "业务线" if by_company else "公司"
    lines = [
        f"| 日期 | 文章 | {heading} | 核实状态 | 阅读状态 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for article in articles:
        title = escape_cell(article.title).replace("[", r"\[").replace("]", r"\]")
        link = f"[{title}]({prefix}articles/{article.filename})"
        company_or_business = (article.business or "—") if by_company else "、".join(article.companies)
        lines.append(
            f"| {article.date_label} | {link} | {escape_cell(company_or_business)} | {article.status} | {article.reading} |"
        )
    return lines


def render_indexes(articles: list[Article]) -> dict[str, str]:
    by_year = defaultdict(list)
    by_company = defaultdict(list)
    for article in articles:
        if article.sort_date != "待核":
            by_year[article.sort_date[:4]].append(article)
        for company in article.companies:
            by_company[company].append(article)

    notice = "<!-- 运行 python scripts/update_indexes.py 更新此页。 -->"
    years = ["# 按年份查阅", "", notice, "", "[返回首页](../README.md)", ""]
    companies = ["# 按公司查阅", "", notice, "", "[返回首页](../README.md) · [按年份查阅](../timeline/README.md)", ""]
    pending = ["# 待核实线索", "", notice, "", "[返回首页](README.md)", "",
               "这里列出仍需补充日期、首发原文、作者身份或其他证据的公开线索。", ""]
    pending.extend(article_table([article for article in articles if article.status == "待核实"], ""))

    pages = {}
    for year, entries in sorted(by_year.items(), reverse=True):
        title = f"{year} 互联网大厂员工长文合集" if year == "2026" else f"{year} 年职场文章"
        years.append(f"- [{title}]({year}.md) · {len(entries)} 条")
        lines = [
            f"# {title}", "", notice, "",
            "[全部年份](README.md) · [按公司查阅](../companies/README.md) · [待核实线索](../pending.md)", "",
            "按首发或可追溯的公开传播日期排列。日期依据和原文链接见每篇记录。", "",
        ]
        lines.extend(article_table(entries, "../"))
        pages[f"timeline/{year}.md"] = lines

    company_names = sorted(by_company, key=lambda name: (name == "未披露", name.casefold()))
    for name in company_names:
        anchor = re.sub(r"[^\w -]", "", name.lower()).replace(" ", "-")
        companies.append(f"- [{name}](#{anchor})")
    for name in company_names:
        companies.extend(["", f"## {name}", ""])
        companies.extend(article_table(by_company[name], "../", by_company=True))

    pages.update({"timeline/README.md": years, "companies/README.md": companies, "pending.md": pending})
    return {path: "\n".join(lines).rstrip() + "\n" for path, lines in pages.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="根据文章记录更新公司、年份及待核实目录")
    parser.add_argument("--check", action="store_true", help="检查目录是否有未同步的改动")
    args = parser.parse_args()
    articles = sorted(
        (load_article(path) for path in (ROOT / "articles").glob("*.md")),
        key=lambda article: (article.sort_date == "待核", article.sort_date, article.filename),
    )
    outdated = []
    for name, content in render_indexes(articles).items():
        output = ROOT / name
        if output.is_file() and output.read_text(encoding="utf-8") == content:
            continue
        if args.check:
            outdated.append(name)
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(content, encoding="utf-8", newline="\n")
    if outdated:
        parser.exit(1, "目录未同步。\n" + "\n".join(outdated) + "\n")


if __name__ == "__main__":
    main()
