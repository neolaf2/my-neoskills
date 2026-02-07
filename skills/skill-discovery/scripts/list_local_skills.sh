#!/bin/bash
# List all locally installed skills with their descriptions
# Usage: ./list_local_skills.sh [search_term]

SKILLS_DIR="${HOME}/.claude/skills"

if [ ! -d "$SKILLS_DIR" ]; then
    echo "No skills directory found at $SKILLS_DIR"
    exit 1
fi

search_term="$1"

echo "=== Local Claude Code Skills ==="
echo ""

for skill_dir in "$SKILLS_DIR"/*/; do
    if [ -d "$skill_dir" ]; then
        skill_name=$(basename "$skill_dir")
        skill_file="$skill_dir/SKILL.md"

        if [ -f "$skill_file" ]; then
            # Extract description from YAML frontmatter (handle multi-line and quoted descriptions)
            description=$(sed -n '/^---$/,/^---$/p' "$skill_file" | grep -A1 "^description:" | tr '\n' ' ' | sed 's/description: *//; s/---.*//; s/^"//; s/"$//' | head -c 120)

            # If search term provided, filter results
            if [ -n "$search_term" ]; then
                if echo "$skill_name $description" | grep -qi "$search_term"; then
                    echo "[$skill_name]"
                    echo "  $description"
                    echo "  Path: $skill_dir"
                    echo ""
                fi
            else
                echo "[$skill_name]"
                echo "  $description"
                echo ""
            fi
        fi
    fi
done
