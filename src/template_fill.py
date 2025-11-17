# template_fill.py

from typing import List, Dict, Any


def fill_section_title(title: str) -> str:
    """Standard formatting for section titles."""
    return f"\n\n## {title}\n"


def format_experience_entry(exp: Dict[str, Any], bullets: List[str]) -> str:
    """Formats a single experience block for output."""
    header = f"**{exp['role']}**, {exp['company']}  —  {exp['date']}"
    formatted_bullets = "\n".join([f"- {b}" for b in bullets])
    return f"{header}\n{formatted_bullets}"


def format_project_entry(proj: Dict[str, Any]) -> str:
    header = f"**{proj['title']}** — {proj.get('date','')}"
    desc = proj.get("description", "")
    return f"{header}\n- {desc}"


def format_publication(pub: Dict[str, Any]) -> str:
    return f"- {pub}"


def build_custom_cv(
    cv: Dict[str, Any],
    ranked_skills: List[str],
    relevant_exp_order: List[int],
    matched_bullets: Dict[int, List[str]],
    relevant_projects: List[int],
    relevant_publications: List[int],
    template: Dict[str, str] = None,
) -> str:
    """
    Constructs the final tailored CV.

    template fields:
        {info}
        {education}
        {skills}
        {experience}
        {projects}
        {publications}

    If no template provided, uses a built-in minimal template.
    """

    if template is None:
        template = {
            "root": (
                "{info}\n\n"
                "{education}\n\n"
                "{skills}\n\n"
                "{experience}\n\n"
                "{projects}\n\n"
                "{publications}"
            )
        }

    # --- INFO ---
    info_text = fill_section_title("Info") + cv["info"]

    # --- EDUCATION ---
    education_text = fill_section_title("Education") + cv["education"]

    # --- SKILLS ---
    skills_joined = ", ".join(ranked_skills)
    skills_text = fill_section_title("Skills") + skills_joined

    # --- EXPERIENCE ---
    experience_blocks = []
    for exp_index in relevant_exp_order:
        exp = cv["experience"][exp_index]
        bullets = matched_bullets.get(exp_index, [])
        block = format_experience_entry(exp, bullets)
        experience_blocks.append(block)

    experience_text = fill_section_title("Experience") + "\n\n".join(experience_blocks)

    # --- PROJECTS ---
    if relevant_projects:
        projects_blocks = [
            format_project_entry(cv["projects"][pi]) for pi in relevant_projects
        ]
        projects_text = fill_section_title("Projects") + "\n\n".join(projects_blocks)
    else:
        projects_text = ""

    # --- PUBLICATIONS ---
    if relevant_publications:
        publications_blocks = [
            format_publication(cv["publications"][pi]) for pi in relevant_publications
        ]
        publications_text = (
            fill_section_title("Publications")
            + "\n".join(publications_blocks)
        )
    else:
        publications_text = ""

    return template["root"].format(
        info=info_text.strip(),
        education=education_text.strip(),
        skills=skills_text.strip(),
        experience=experience_text.strip(),
        projects=projects_text.strip(),
        publications=publications_text.strip(),
    ).strip()
