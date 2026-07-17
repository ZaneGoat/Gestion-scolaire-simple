import os

def replace_in_dir(dir_path):
    for root, dirs, files in os.walk(dir_path):
        for file in files:
            if file.endswith('.html'):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                new_content = content.replace(' - ScolarX', '')
                new_content = new_content.replace('ScolarX - ', '')
                new_content = new_content.replace('ScolarX', 'Système')
                # remove logo span
                new_content = new_content.replace('<span class="logo">SX</span>', '')
                if content != new_content:
                    print(f"Updated {path}")
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new_content)

replace_in_dir(r'C:\Users\user\Desktop\secendPro\imane\templates')
