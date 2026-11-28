#!/usr/bin/env python3
"""
tools/patch_all_ui.py - Полная русификация и разблокировка OpenRouter/BYOM в Antigravity Web UI.
"""
import sys
import os

def patch(file_path):
    print(f"[*] Patching {file_path}...")
    with open(file_path, "r", encoding="utf-8") as f:
        c = f.read()

    orig_len = len(c)

    # 1. Разблокировка секции кастомных моделей в селекторе моделей
    # В cYb (селектор над полем ввода):
    c = c.replace("customModels:g,supportsCustomModels:h,showCustomModelHeader:O,", "customModels:g,supportsCustomModels:!0,showCustomModelHeader:!0,")
    # В jdc (другой селектор):
    c = c.replace("customModels:u,supportsCustomModels:x,showCustomModelHeader:y,", "customModels:u,supportsCustomModels:!0,showCustomModelHeader:!0,")

    # В SXb (компонент секции кастомных моделей):
    c = c.replace('{className:"opacity-50"},"Custom")', '{className:"opacity-70 font-semibold"},"Пользовательские модели (OpenRouter)")')
    c = c.replace('A.createElement(ty,{id:f},"Add Model")', 'A.createElement(ty,{id:f},"Добавить модель ИИ")')
    c = c.replace('b&&!e?"cursor-not-allowed":""', '""')
    c = c.replace('b&&(e?A.createElement(A.Fragment', 'b&&(!0?A.createElement(A.Fragment')

    # Заголовки в ModelSelector:
    c = c.replace('n?"Best of N Models":"Model"', 'n?"Выбор моделей":"Модель ИИ"')
    c = c.replace('"No models available"', '"Нет доступных моделей"')
    c = c.replace('"Loading models..."', '"Загрузка моделей..."')
    c = c.replace('A.createElement("span",null,"Refresh")', 'A.createElement("span",null,"Обновить")')
    c = c.replace('A.createElement("span",{className:"text-xs flex-1"},"View Usage")', 'A.createElement("span",{className:"text-xs flex-1"},"Использование квот")')
    c = c.replace('A.createElement("span",null,"Select Model")', 'A.createElement("span",null,"Выбрать модель")')

    # 2. Русификация плейсхолдера поля ввода (Ask anything...)
    c = c.replace('"Ask anything, @ to mention"', '"Спросите что угодно, @ контекст"')
    c = c.replace('"Message subagent, @ to mention"', '"Сообщение субагенту, @ контекст"')
    c = c.replace('", / for actions"', '", / команды"')

    # 3. Русификация кнопок сайдбара
    c = c.replace('text:"New Conversation"', 'text:"Новый чат"')
    c = c.replace('tooltipText:"New Conversation"', 'tooltipText:"Новый чат"')
    c = c.replace('aria-label:"New Conversation"', 'aria-label:"Новый чат"')
    c = c.replace('text:"Conversation History"', 'text:"История чатов"')
    c = c.replace('tooltipText:"Conversation History"', 'tooltipText:"История чатов"')
    c = c.replace('text:"Settings"', 'text:"Настройки"')
    c = c.replace('tooltipText:"Settings"', 'tooltipText:"Настройки"')
    c = c.replace('text:"Customizations"', 'text:"Навыки и плагины"')
    c = c.replace('tooltipText:"Customizations"', 'tooltipText:"Навыки и плагины"')
    c = c.replace('text:"Provide Feedback"', 'text:"Отзыв"')

    # 4. Русификация левого меню настроек (Gtb Map)
    c = c.replace('General:"General"', 'General:"Общие"')
    c = c.replace('Appearance:"Appearance"', 'Appearance:"Внешний вид"')
    c = c.replace('Models:"Models"', 'Models:"Модели ИИ"')
    c = c.replace('Customization:"Customizations"', 'Customization:"Навыки и плагины"')
    c = c.replace('Notifications:"Notifications"', 'Notifications:"Уведомления"')
    c = c.replace('Shortcuts:"Shortcuts"', 'Shortcuts:"Горячие клавиши"')
    c = c.replace('Developer:"Developer"', 'Developer:"Для разработчиков"')
    c = c.replace('App:"App"', 'App:"Приложение"')

    # 5. Русификация экрана Models & Usage (FLb)
    c = c.replace('A.createElement("span",null,"Models & Usage")', 'A.createElement("span",null,"Модели и квоты")')
    c = c.replace('description:"Manage your model quota and credits."', 'description:"Управление квотами моделей и кредитами ИИ."')
    c = c.replace('A.createElement(w3,{title:"Plan"}', 'A.createElement(w3,{title:"Тарифный план"}')
    c = c.replace('"Your Plan: "', '"Ваш тарифный план: "')
    c = c.replace('A.createElement(w3,{title:"Model Credits"}', 'A.createElement(w3,{title:"Кредиты ИИ"}')
    c = c.replace('label:"Enable AI Credit Overages"', 'label:"Использовать кредиты ИИ сверх квоты"')
    c = c.replace('A.createElement(w3,{title:"Model Quota"', 'A.createElement(w3,{title:"Квоты моделей"')
    c = c.replace('"See Activity"', '"История"')
    c = c.replace('"Get More AI Credits"', '"Купить кредиты"')

    # 6. Русификация заголовков в сайдбаре проектов/чатов
    c = c.replace('header:"Projects"', 'header:"Проекты"')
    c = c.replace('header:"Workspaces"', 'header:"Рабочие области"')
    c = c.replace('header:"Conversations"', 'header:"Чаты"')

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(c)

    print(f"[OK] Patched {file_path}: length {orig_len} -> {len(c)}")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        patch(p)
