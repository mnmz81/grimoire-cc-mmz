---
tags: [article-writing]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

תסדר לי את הטיוטה הזאת לפוסט בבלוג. שתהיה קריאה יותר ושלא תסביר דברים שכל מפתח Angular כבר יודע. תשמור אותה כטיוטה ב-content/blog.

בעולם של היום, ניהול state הוא אחד האתגרים החשובים ביותר בפיתוח פרונטאנד, ו-Angular לא יוצאת דופן.

לפני שנתחיל, חשוב להבין מה זה signal. signal הוא ערך שעוטף מידע ומודיע לכל מי שקורא אותו כשהערך משתנה. יוצרים אותו עם signal(), קוראים אותו כמו פונקציה, ומעדכנים עם set או update. יש גם computed, שמחשב ערך חדש מתוך signals אחרים, ו-effect שמריץ קוד כשמשהו משתנה.

בפרויקט שלי, מסך רשימת הפרויקטים היה בנוי כולו על RxJS. היו בו 14 subscriptions, ובכל פעם ששכחתי unsubscribe משהו דלף. בחודש האחרון מצאתי שני באגים כאלה.

אחרי הרבה ניסיונות, מה שעבד בסוף: להעביר את מצב ה-theme והפילטרים ל-signals, ולהשאיר את קריאות ה-HTTP ב-RxJS. ככה ירדתי מ-14 subscriptions ל-3, ושני הבאגים של ה-unsubscribe נעלמו.

חשוב לציין שזה לא היה פשוט. המעבר לקח לי שבועיים, בעיקר כי הייתי בטוח שאפשר להעביר הכול ל-signals, ובזבזתי כמה ימים על ניסיון להפוך גם את ה-HTTP ל-signals. אני חושב שזו הייתה הטעות הכי גדולה שלי.

לסיכום, signals הם כלי חשוב שכל מפתח Angular צריך להכיר, והם יכולים לשפר משמעותית את איכות הקוד שלכם.

Input files: content/blog/angular-signals-in-practice.md, content/blog/building-agents-with-google-adk.md, content/blog/notes-on-streaming-algorithms.md
