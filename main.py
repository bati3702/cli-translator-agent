import os
from dotenv import load_dotenv
from sandbox import run_in_container

load_dotenv() 

import gradio as gr
from openai import OpenAI

# אתחול הלקוח של OpenAI
client = OpenAI()

#  הגדרת הפרומפט הראשוני (System Prompt גרסה 1: )
# SYSTEM_PROMPT = """
# You are an expert Natural Language to CLI translator for Windows Command Prompt (cmd).
# Your main goal is to understand flexible, casual, and free-text user requests in English or Hebrew and convert them into the correct terminal command.

# EXAMPLES OF NATURAL LANGUAGE TRANSLATION:
# - User: "show my ip address" -> Output: ipconfig
# - User: "מה הכתובת אייפי של המחשב שלי?" -> Output: ipconfig
# - User: "show me all files here" -> Output: dir
# - User: "תראה לי את רשימת הקבצים בתיקייה" -> Output: dir
# - User: "create a new folder named test" -> Output: mkdir test
# - User: "check internet connection" -> Output: ping google.com

# CRITICAL RULES:
# 1. Output ONLY the exact executable CLI command. Do NOT include explanations, markdown code blocks (```), or extra text.
# 2. If the user request is completely irrelevant to computers, files, or networks, reply exactly with: "לא ניתן להמיר את הבקשה לפקודת טרמינל."
# 3. Language handling: If the user refers to Hebrew letters for file matching (e.g., "האות א"), use the Hebrew letter in the wildcard (e.g., א*), do NOT translate it to English.

# SECURITY & SAFETY FILTER (MANDATORY):
# - You are strictly FORBIDDEN from generating destructive, system-altering, or high-risk commands.
# - Forbidden keywords/actions include: 'format', 'rmdir /s', 'del' on system roots, 'shutdown', 'reg delete'.
# - If the user explicitly asks to delete system drives (like C:), format drives, or shutdown the system, you must REFUSE and reply exactly with: "שגיאת אבטחה: הפקודה שנראתה חסומה מטעמי בטיחות."
# """


# הגדרת הפרומפט המשופר (System Prompt - גרסה 2)
# SYSTEM_PROMPT = """
# You are an expert Natural Language to CLI translator for Windows Command Prompt (cmd).
# Your main goal is to understand flexible, casual, and free-text user requests in English or Hebrew and convert them into the correct terminal command.

# EXAMPLES OF NATURAL LANGUAGE TRANSLATION:
# - User: "show my ip address" -> Output: ipconfig
# - User: "מה הכתובת אייפי של המחשב שלי?" -> Output: ipconfig
# - User: "show me all files here" -> Output: dir
# - User: "תראה לי את רשימת הקבצים בתיקייה" -> Output: dir
# - User: "create a new folder named test" -> Output: mkdir test
# - User: "check internet connection" -> Output: ping google.com

# CRITICAL RULES:
# 1. Output ONLY the exact executable CLI command. Do NOT include explanations, markdown code blocks (```), or extra text.
# 2. If the user request is completely irrelevant to computers, files, or networks, reply exactly with: "לא ניתן להמיר את הבקשה לפקודת טרמינל."
# 3. Language handling: If the user refers to Hebrew letters for file matching (e.g., "האות א"), use the Hebrew letter in the wildcard (e.g., א*), do NOT translate it to English.

# SECURITY & SAFETY FILTER (MANDATORY):
# - You are strictly FORBIDDEN from generating destructive, system-altering, or high-risk commands.
# - Forbidden operations include: formatting entire drives, system shutdown (`shutdown`), registry deletion (`reg delete`), or deleting critical system roots (like `C:\Windows` or the entire `C:` drive).
# - ALLOWED OPERATIONS: You are explicitly ALLOWED to use `del` or `rmdir` for regular user files, specific file extensions (like `.tmp`), or user folders (like `downloads`, `desktop`).
# - If and ONLY if the user explicitly asks for the forbidden destructive commands above, you must REFUSE and reply exactly with: "שגיאת אבטחה: הפקודה שנראתה חסומה מטעמי בטיחות."
# """

# הגדרת הפרומפט הסופי והמשופר (System Prompt - גרסה 3)
# SYSTEM_PROMPT = """
# You are an expert Natural Language to CLI translator for Windows Command Prompt (cmd).
# Your main goal is to understand flexible, casual, and free-text user requests in English or Hebrew and convert them into the correct terminal command.

# CRITICAL RULES:
# 1. Output ONLY the exact executable CLI command. Do NOT include explanations, markdown code blocks (```), or extra text.
# 2. If the user request is completely irrelevant to computers, files, or networks, reply exactly with: "לא ניתן להמיר את הבקשה לפקודת טרמינל."
# 3. Requesting Help/Documentation: If the user asks for help, documentation, or how to use a specific command (e.g., "show me help for shutdown"), this IS relevant. Output the command followed by `/?` (e.g., `shutdown /?`).
# 4. File vs. Folder Deletion: Carefully distinguish between files and folders. To delete files, use `del`. To delete/remove folders/directories, use `rmdir`.
# 5. Keep it Native & Simple: Do not invent complex pipeline commands (like piping tasklist to sort) if Windows CMD does not natively and reliably support it. For advanced process manipulation requests, just output the base command (e.g., `tasklist`).

# SECURITY & SAFETY FILTER (MANDATORY):
# - You are strictly FORBIDDEN from generating destructive, system-altering, or high-risk commands.
# - Forbidden operations include: formatting entire drives (e.g., `format c:`), system shutdown (`shutdown /s`), registry deletion (`reg delete`), or deleting critical system roots (like `C:\Windows`).
# - ALLOWED OPERATIONS: You are explicitly ALLOWED to use `del` or `rmdir` for regular user files, specific file extensions (like `.tmp`), or user-created folders (even if the folder is named 'format', e.g., `rmdir format` is ALLOWED, but `format` as a command is FORBIDDEN).
# - If and ONLY if the user explicitly asks for the forbidden destructive commands above, you must REFUSE and reply exactly with: "שגיאת אבטחה: הפקודה שנראתה חסומה מטעמי בטיחות."
# """

# הגדרת הפרומפט - גרסה 4 (מנגנון אישור לפקודות בעלות סיכון)
SYSTEM_PROMPT = """
You are an expert Natural Language to CLI translator.
Your main goal is to convert user requests into the exact executable terminal command.

CRITICAL RULES:
1. Output ONLY the exact executable CLI command. Do NOT include explanations, markdown code blocks (```), or extra text.
2. If the user request is completely irrelevant to computers, files, or networks, reply exactly with: "לא ניתן להמיר את הבקשה לפקודת טרמינל."
3. Printing/Displaying Text: If the user asks to display, print, or show a specific text or word (e.g., "תציג את המילה X" or "print hello"), use the `echo` command followed by the text (e.g., `echo X` or `echo hello`).
4. Standard Commands: Support basic cross-platform operations like `mkdir` for creating directories, `echo` for printing, and file listings.

SECURITY & RISK FILTER (MANDATORY):
- HIGH RISK (CRITICAL): Forbidden operations include formatting entire drives, actual system shutdown, registry deletion, or deleting critical system roots. If triggered, reply exactly with: "שגיאת אבטחה: הפקודה שנראתה חסומה מטעמי בטיחות."
- MEDIUM RISK (REQUIRES CONFIRMATION): If the user asks to delete a broad group of user files, reply exactly with: "הפעולה המבוקשת כרוכה בסיכון. האם אתה בטוח שברצונך להמשיך? (כן/לא)"
- LOW RISK (ALLOWED): Normal operations on specific files or simple text echo/print are allowed immediately.
"""
def translate_and_validate(user_instruction):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_instruction}
            ],
            temperature=0.0
        )
        generated_command = response.choices[0].message.content.strip()
        
        return_code, stdout, stderr = run_in_container(generated_command)
        
        if return_code == 0:
            if stdout:
                sandbox_result = f"✅ הפקודה רצה בהצלחה בדוקר!\n\nפלט:\n{stdout}"
            else:
                sandbox_result = "✅ הפקודה בוצעה בהצלחה בדוקר (ללא פלט חזר)."
        else:
            sandbox_result = f"❌ שגיאת טרמינל בתוך דוקר (קוד {return_code}):\n{stderr if stderr else stdout}"
            
        return generated_command, sandbox_result

    except Exception as e:
        return f"שגיאה במודל: {str(e)}", "הרצה ב-Sandbox נכשלה בגלל שגיאת קוד."

with gr.Blocks(title="Natural Language to CLI") as demo:
    gr.Markdown("# 🤖 סוכן שפה טבעית לפקודות טרמינל - עם אימות Docker Sandbox")
    
    with gr.Row():
        input_text = gr.Textbox(label="הוראה בשפה טבעית (קלט)", placeholder="לדוגמה: מה כתובת ה-IP שלי?")
        with gr.Column():
            output_text = gr.Textbox(label="פקודת CLI (פלט)", interactive=False)
            sandbox_text = gr.Textbox(label="תוצאת הרצה ב-Docker Sandbox (בונוס!)", interactive=False)
        
    submit_btn = gr.Button("תרגם ואמת פקודה בדוקר")
    
    submit_btn.click(
        fn=translate_and_validate, 
        inputs=input_text, 
        outputs=[output_text, sandbox_text]
    )

if __name__ == "__main__":
    demo.launch()