#!/usr/bin/env bash
# Synchronizes all Digital Worker skills from ai-factory/skills/ into
# .gemini/skills/ using portable relative symlinks.
#
# Usage:
#   ./.gemini/scripts/sync-skills.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
FACTORY_SKILLS_DIR="${REPO_ROOT}/ai-factory/skills"
GEMINI_SKILLS_DIR="${REPO_ROOT}/.gemini/skills"

if [[ ! -d "${FACTORY_SKILLS_DIR}" ]]; then
  echo "Error: Source skills directory not found: ${FACTORY_SKILLS_DIR}" >&2
  exit 1
fi

mkdir -p "${GEMINI_SKILLS_DIR}"

# 1. Prune broken symlinks in .gemini/skills/ (never touches real directories like code-review/)
for entry in "${GEMINI_SKILLS_DIR}"/*; do
  [[ -L "${entry}" ]] || continue
  if [[ ! -e "${entry}" ]]; then
    echo "Pruning broken symlink: $(basename "${entry}")"
    rm "${entry}"
  fi
done

# 2. Link every skill directory containing SKILL.md using a relative path
linked_count=0
for skill_dir in "${FACTORY_SKILLS_DIR}"/*/; do
  [[ -d "${skill_dir}" ]] || continue
  [[ -f "${skill_dir}/SKILL.md" ]] || continue

  skill_name="$(basename "${skill_dir}")"
  target_rel="../../ai-factory/skills/${skill_name}"
  link_path="${GEMINI_SKILLS_DIR}/${skill_name}"

  if [[ -e "${link_path}" && ! -L "${link_path}" ]]; then
    echo "Error: Cannot link '${skill_name}'; a non-symlink directory already exists at ${link_path}" >&2
    exit 1
  fi

  ln -sfn "${target_rel}" "${link_path}"
  echo "Linked: .gemini/skills/${skill_name} -> ${target_rel}"
  linked_count=$((linked_count + 1))
done

echo "Done (${linked_count} AI Factory skill(s) synced)."
