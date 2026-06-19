import re
import pandas as pd
import shutil

def clean_and_export():
    # Backup original file just in case
    shutil.copyfile("rawText.txt", "rawText_backup.txt")
    
    with open("rawText.txt", "r", encoding="utf-8") as f:
        content = f.read()

    # Step 1: Remove all variations of the tags: DE 1 0 1 1.1 etc.
    # The regex handles spaces and newlines between the parts
    tag_pattern = r'(?:DE|TB|KHO)[\s\n]+1[\s\n]+0[\s\n]+1[\s\n]+(?:1\.1|2\.1)'
    content = re.sub(tag_pattern, '', content, flags=re.IGNORECASE)

    # Step 2: Split by End
    blocks = re.split(r'(?im)^End\s*$', content)

    cleaned_text_lines = []
    excel_rows = []

    for block in blocks:
        block = block.strip()
        if not block:
            continue
            
        if block.startswith('Group'):
            continue

        # Extract image if any
        image = ""
        img_match = re.search(r'(?im)^image\s+copy\s+\d+\.png\s*$', block)
        if img_match:
            image = img_match.group(0).strip()
            block = block[:img_match.start()] + block[img_match.end():]

        # Replace all newlines with spaces
        joined_block = re.sub(r'\s+', ' ', block).strip()
        
        # Remove the leading question ID (e.g., "114 ")
        joined_block = re.sub(r'^\d{3}\s+', '', joined_block)

        # Match options
        opt_match = re.search(r'^(.*)\b1\s+((?:(?!\b2\s).)*?)\s+2\s+((?:(?!\b3\s).)*?)\s+3\s+((?:(?!\b4\s).)*?)\s+4\s+((?:(?!\b5\s).)*?)(?:\s+5\s+(.*))?$', joined_block)
        
        q_text = ""
        options = []
        if opt_match:
            q_text = opt_match.group(1).strip()
            options.append(opt_match.group(2).strip())
            options.append(opt_match.group(3).strip())
            options.append(opt_match.group(4).strip())
            if opt_match.group(6):
                options.append(opt_match.group(5).strip())
                options.append(opt_match.group(6).strip())
            else:
                options.append(opt_match.group(5).strip())
        else:
            # Fallbacks
            opt_match_3 = re.search(r'^(.*)\b1\s+((?:(?!\b2\s).)*?)\s+2\s+((?:(?!\b3\s).)*?)\s+3\s+(.*)$', joined_block)
            if opt_match_3:
                q_text = opt_match_3.group(1).strip()
                options.append(opt_match_3.group(2).strip())
                options.append(opt_match_3.group(3).strip())
                options.append(opt_match_3.group(4).strip())
            else:
                opt_match_2 = re.search(r'^(.*)\b1\s+((?:(?!\b2\s).)*?)\s+2\s+(.*)$', joined_block)
                if opt_match_2:
                    q_text = opt_match_2.group(1).strip()
                    options.append(opt_match_2.group(2).strip())
                    options.append(opt_match_2.group(3).strip())
                else:
                    q_text = joined_block

        # Clean options and find correct one
        correct_idx = -1
        clean_opts = []
        for i, opt in enumerate(options):
            if opt.startswith('*'):
                correct_idx = i
                opt = opt[1:].strip()
            elif ' * ' in opt:
                correct_idx = i
                opt = opt.replace(' * ', ' ').strip()
            elif opt.startswith('* '):
                correct_idx = i
                opt = opt[2:].strip()
            clean_opts.append(opt)

        if correct_idx == -1 and len(clean_opts) > 0:
            correct_idx = 0

        # Build clean text representation
        cleaned_text_lines.append(q_text)
        if image:
            cleaned_text_lines.append(f"[{image}]")
        for i, opt in enumerate(clean_opts):
            if i == correct_idx:
                cleaned_text_lines.append(f"* {opt}")
            else:
                cleaned_text_lines.append(opt)
        cleaned_text_lines.append("") # empty line between questions

        # Excel
        if not clean_opts:
            continue
            
        row_opts = clean_opts.copy()
        while len(row_opts) < 5:
            row_opts.append('')
        row_opts = row_opts[:5]
        
        row = {
            'Question Text': q_text,
            'Question Type': 'Multiple Choice',
            'Option 1': row_opts[0],
            'Option 2': row_opts[1],
            'Option 3': row_opts[2],
            'Option 4': row_opts[3],
            'Option 5': row_opts[4],
            'Correct Answer': correct_idx + 1,
            'Time in seconds': 30,
            'Image Link': image
        }
        excel_rows.append(row)

    # Write cleaned text back
    with open("rawText_cleaned.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(cleaned_text_lines))

    # Write Excel
    df = pd.DataFrame(excel_rows)
    df.to_excel("quizizz_import.xlsx", index=False)
    print(f"Processed {len(excel_rows)} questions.")

if __name__ == "__main__":
    clean_and_export()
