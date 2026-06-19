import re
import json
import os
import shutil

def move_images_to_public():
    if not os.path.exists('public/imgs'):
        os.makedirs('public/imgs')
    for file in os.listdir('.'):
        if file.endswith('.png') or file.endswith('.jpg'):
            shutil.copy(file, os.path.join('public/imgs', file))

def build_data():
    with open('rawText.txt', 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by double newline to separate questions
    blocks = re.split(r'\n\s*\n', content.strip())

    questions = []
    
    for idx, block in enumerate(blocks):
        block = block.strip()
        if not block or block.startswith('Group'):
            continue

        lines = block.split('\n')
        
        q_text = ""
        image = ""
        options = []
        correct_answer = 0
        
        # Parse lines
        in_options = False
        opt_idx = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            img_match = re.match(r'^\[(.*\.png)\]$', line, re.IGNORECASE)
            if img_match:
                image = img_match.group(1).strip()
                continue
                
            # If line is an option (either starts with * or we already hit an option)
            # Actually, options are usually the last lines.
            # But we might have multi-line question text.
            # Let's see if line is an option: "All-c-uses." or "* Cả a và b đều đúng."
            # Since the new format is very clean:
            # - Question text at top
            # - Maybe [image.png]
            # - Then options, with `*` for correct one
            # The options are just the lines that come after the question/image.
            # Usually there are 2 to 5 options. Let's just collect all lines that are not the first line (question text) and not image.
            pass

        image = None
        
        # Extract image if present anywhere in the block
        new_lines = []
        for line in lines:
            img_match = re.search(r'\[(.*?\.png)\]', line, re.IGNORECASE)
            if img_match:
                image = img_match.group(1).strip()
                line = re.sub(r'\[.*?\.png\]', '{{IMAGE}}', line, flags=re.IGNORECASE).strip()
            if line:
                new_lines.append(line)
        lines = new_lines
                
        # Find where options start. Assume options are the last N lines.
        # We look from bottom up to find the line starting with '*'.
        # Usually there are 4 options. So options are from len(lines)-4 to len(lines).
        # Sometimes 2 or 3 or 5 options. Let's find the '*' line.
        star_idx = -1
        for i in range(len(lines)-1, -1, -1):
            if lines[i].startswith('*') or lines[i].startswith(' *'):
                star_idx = i
                break
                
        if star_idx == -1:
            if 'Ký hiệu không sử dụng' in block: print("SKIPPED: no star")
            continue
            
        # We assume the options block is the continuous lines around star_idx 
        # that look like options (short, or just the last few lines).
        # Actually, let's just assume the last N lines are options.
        # Usually N is the number of lines from the start of options to the end.
        # If star_idx is near the end (e.g. within last 5 lines), we can guess.
        # Let's say all lines from the first option to the end are options.
        # How to know the first option? If star_idx is e.g. len-3, options might start at len-4.
        # A simple heuristic: The last 4 lines are options, unless there are fewer lines.
        # Let's find the first line of options by assuming it starts 1-3 lines before star_idx,
        # usually 4 options total. Let's just assume all lines after the question text are options.
        # Wait, if we just assume the last N lines (where N is usually 4, but could be 2,3,4,5).
        # We can look at the lines: if it's 4 lines, and one has *, it's 4 options.
        # Let's just find the first line that is an option. If it's a standard multiple choice,
        # the options are the last few lines. 
        # Let's collect all lines from the first short line before star_idx, or just max 5 lines.
        num_options = 4
        # Just use a simple rule: everything before the options is question text.
        # Let's find the boundary. The boundary is at `star_idx - (something)`.
        # Actually, let's find the longest consecutive block of lines at the end.
        # Let's assume options are the lines from `max(1, len(lines)-4)` to the end if there are 4 options.
        # Wait, some questions have 2, 3, 5 options.
        # Let's just read backwards until we hit a long line or we reach 5 options.
        # Actually, let's just use the fact that options don't end with ':' and question text often does.
        # Or, just assume all lines from `lines[1]` are options if no image, otherwise `lines[2]`.
        # Wait, what if question is multi-line? "Với giá trị nào của n...:\n1\n2\n3\n4".
        # Then the question text is everything before the last 4 lines (if there are 4 options).
        # We can count total lines.
        opt_start = len(lines) - 1
        while opt_start > 0 and opt_start > star_idx - 5 and opt_start >= len(lines) - 5:
            opt_start -= 1
        # Now opt_start points to the line before the options, maybe?
        # Actually, let's just use a fixed number of options if possible. We can find the 'first' option.
        # If there are 4 options, they are the last 4 lines.
        # Let's find how many options by looking at the last few lines.
        # If len(lines) >= 5, it's likely the last 4 are options.
        opt_start = len(lines) - 4
        if opt_start < 1: opt_start = 1
        
        # Refinement: if star_idx < opt_start, we must adjust opt_start.
        if star_idx < opt_start:
            opt_start = star_idx
            
        # Refinement: if the line before opt_start does not end with '?' or ':', maybe it's 5 options?
        if opt_start > 1 and (lines[opt_start-1] in ['A', 'B', 'C', 'D'] or lines[opt_start-1].startswith('Cả ')):
             opt_start -= 1
             
        q_text = ' '.join(lines[:opt_start])
        rest = lines[opt_start:]

                
        # The remaining are options
        for i, opt in enumerate(rest):
            if opt.startswith('*'):
                correct_answer = i
                options.append(opt[1:].strip())
            elif opt.startswith(' * '):
                correct_answer = i
                options.append(opt.replace(' * ', '').strip())
            else:
                options.append(opt)
                
        if len(options) == 0:
            if 'Ký hiệu không sử dụng' in block: print("SKIPPED: no options")
            continue
            
        questions.append({
            'id': idx + 1,
            'question': q_text,
            'image': '/imgs/' + image if image else None,
            'options': options,
            'correctAnswer': correct_answer
        })

    # Ensure src/data exists
    os.makedirs('src/data', exist_ok=True)
    with open('src/data/quiz.json', 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

    print(f"Built {len(questions)} questions.")

if __name__ == "__main__":
    move_images_to_public()
    build_data()
