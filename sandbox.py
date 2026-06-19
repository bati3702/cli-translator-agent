import subprocess
import os

def run_in_container(command, timeout=8):
    """
    מקבלת פקודה, מנקה אותה, ומריצה אותה בתוך Docker Container מאובטח
    ומבודד לחלוטין לפי דרישות האבטחה של הפרויקט.
    """
    # ניקוי רווחים וגרשים מיותרים מהפקודה שהתקבלה מהמודל
    command = command.strip().strip("'").strip('"')
    
    # הגנה פשוטה - אם המודל החזיר הודעת חסימה, אין טעם להריץ בדוקר
    if "שגיאת אבטחה" in command or "כרוכה בסיכון" in command or "לא ניתן להמיר" in command:
        return 0, "", "הפקודה נחסמה או דורשת אישור – הרצה ב-Sandbox בוטלה."

    # בניית פקודת הדוקר המאובטחת
    container_cmd = [
        'docker', 'run', '--rm', 
        '--network', 'none',       # אין גישה לאינטרנט
        '--read-only',             # מערכת קבצים נעולה
        '--cap-drop', 'ALL',       # ביטול הרשאות מנהל
        '--pids-limit', '64', 
        '--memory', '128m',        # הגבלת זיכרון
        '-v', f'{os.getcwd()}/workdir:/workspace:rw', # חיבור תיקיית העבודה
        '--workdir', '/workspace', 
        '--user', '1000:1000', 
        'ubuntu:24.04', 
        'bash', '-c', f'timeout {timeout}s {command}'
    ]
    
    try:
        # פתרון השגיאה: הוספנו encoding='utf-8' כדי שהעברית והטקסט יקראו בצורה תקינה לחלוטין
        result = subprocess.run(
            container_cmd, 
            capture_output=True, 
            text=True, 
            encoding='utf-8'
        )
        return result.returncode, result.stdout, result.stderr
        
    except Exception as e:
        # במקרה של תקלה כללית
        return 255, "", str(e)