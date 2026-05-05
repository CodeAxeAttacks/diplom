
GRADE_DESCRIPTION = {
    "A+": "уровень топ-менеджмента / правления",
    "A": "уровень вице-президента или руководителя крупного блока",
    "B": "уровень директора департамента или крупного направления",
    "C": "уровень директора, руководителя управления или территориального центра",
    "D": "уровень руководителя центра, технического лидера или сильного эксперта",
    "E": "уровень руководителя направления, начальника отдела или ключевого эксперта",
    "F": "уровень ведущего специалиста, старшего инженера, аналитика, разработчика или менеджера проекта",
    "G": "уровень специалиста или клиентского менеджера",
    "H": "младший или вспомогательный уровень",
    "S": "стажёрский уровень"
}


TASK_LEXICON = {
    "доработ": "development", 
    "разработ": "development", 
    "реализ": "development",

    "исправ": "bugfix", 
    "ошиб": "bugfix", 
    "баг": "bugfix", 
    "краш": "bugfix", 
    "crash": "bugfix",

    "тест": "testing", 
    "qa": "testing", 

    "анализ": "analysis",
    
    
    "cjm":"research",

    "автоматизац": "automation",

    "рефактор": "refactoring",

    "оптимизац": "optimization",

    "документ": "documentation",
    "инструкц": "documentation",

    "мониторинг": "monitoring",

    "релиз": "deployment",
    "депло": "deployment",

    "миграц": "migration",

    "интеграц": "integration",
    "подключ": "integration",

    "настройк": "config",
    "конфиг": "config",

    "дизайн": "design",
    "отрисовк": "design",
    "макет": "design",
    "ленд": "design",
    "анимац": "design",
    
    "маркетинг" : "marketing", 
    "кампан" : "marketing", 
    "смс" : "marketing", 
    "пуш" : "marketing",
    "smm" : "marketing",
    
    "инструкц" : "support",

    "платеж": "payments",
    "перевод": "payments",
    "c2c": "payments", 
    "me2me":"payments", 
    "qr":"payments", 
    "c2b" : "payments",
    "sbp": "payments", 
    "пц" : "payments", 
    "smartvista" : "payments", 
    "рбо" : "payments",
    "пцэк" : "payments",
    "pcek" : "payments" ,
    "пх" : "payments",
    "эквайринг": "payments",

    "soc" : "security",
    "ключ" : "security",
    "siem" : "security",
    "атак" : "security",

    "карт": "cards", 
    "карта": "cards",

    "кредит": "lending",

    "инвестици": "investments",
    "пиф": "investments",

    "кешбэк": "loyalty",
    "премиум": "premium",

    "зп": "salary",
    "зарплат": "salary",

    "накопительн": "deposits",
    "вклад": "deposits",

    "эквайринг": "acquiring",

    "дбо": "digital_banking",

    "витрин": "data_mart",

    "android": "android", 
    "ios": "ios", 
    "web": "web", 
    "app": "mobile_app",

    "api": "api",
    "rest": "rest_api",
    "sdk": "sdk",

    "uikit": "uikit",
    "ui kit": "uikit",

    "dwh": "dwh", 
    "ехд": "dwh",
    "витрин": "data_mart", 
    "дашборд": "dashboard", 
    "вью" : "data_mart", 
    "ehd" : "dwh",
    "выгрузк" : "analytics",

    "crm": "crm", 
    "siebel": "crm",
    
    "дбо": "app", 
    "dbo" : "app",

    "1с": "1c",
    "зуп": "1c",
    "ндфл": "1c",

    "otp": "otp",
    "sms": "sms",

    "сбп": "sbp",

    "sql": "sql",
    
    "сайт" : "website", 
    "страниц" : "website" , 
    "размещени" : "website"
}

PROJECT_GROUP = {

    # 🟣 FRONTEND / UX
    "Дизайн Студия": "frontend_ux",
    "Дизайн продуктов МТС Финтех": "frontend_ux",
    "Mobile Platform": "frontend_ux",
    "Контент Сайта": "frontend_ux",
    "Сайт": "frontend_ux",
    "Research and UX": "frontend_ux",

    # 🟢 DATA
    "Аналитика Данных": "data",
    "Продуктовая Аналитика": "data",
    "Единая витрина": "data",
    "Customer Data Platform": "data",
    "Центр Клиентской Аналитики": "data",

    # 🟠 CRM / MARKETING
    "Маркетинг": "crm_marketing",
    "CRM Marketing Communication": "crm_marketing",
    "Клиентский сервис в digital каналах": "crm_marketing",
    "Аналитический CRM": "crm_marketing",
    "CDB_Communication": "crm_marketing",

    # 🔴 PAYMENTS / FINANCE
    "Платформа Платежей и Переводов": "payments_finance",
    "MTS Pay": "payments_finance",
    "MTS NFC" : "payments_finance",
    "Единый платежный шлюз": "payments_finance",
    "Платежи": "payments_finance",
    "Переводы": "payments_finance",
    "Платежи и Переводы": "payments_finance",
    "Система быстрых платежей": "payments_finance",
    "Эквайринг": "payments_finance",
    "Процессинг электронного кошелька": "payments_finance",
    "Процессинг ЭК :)": "payments_finance",
    "Processing Center": "payments_finance",

    # 🟡 RISKS / FRAUD
    "Центр фрод мониторинга": "risk_fraud",
    "Центр риск-технологий": "risk_fraud",
    "Vulnerability management": "risk_fraud",
    "Smart Fraud Detection": "risk_fraud",
    "Риски": "risk_fraud",
     
    # 🔵  SECURITY
    "Security Operation Center" : "security",

    # 🔵 BACKEND / PLATFORM
    "Universal Microservices Platform": "backend_platform",
    "Microservices Platform": "backend_platform",
    "Корпоративная сервисная шина": "backend_platform",
    "Центр разработки Платформы Банка": "backend_platform",
    "TRUE CORE WEB": "backend_platform",
    "ДБО для юр.лиц DEV": "backend_platform",
    "Центр Разработки CRM": "backend_platform",

    # ⚫ OPERATIONS / SUPPORT
    "Help Desk": "operations_support",
    "IT ServiceDesk": "operations_support",
    "Мониторинг систем": "operations_support",
    "Автоматизация операционных процессов": "operations_support",
    "Ситуационный центр": "operations_support",
    "Coordination Support TS": "operations_support",

    # 🟤 BUSINESS / PRODUCTS
    "Нецелевое кредитование": "business_products",
    "Кредитные карты ": "business_products",
    "POS-кредитование": "business_products",
    "Расчётно-кассовое обслуживание": "business_products",
    "Вклады": "business_products",
    "МТС Инвестиции": "business_products",
    "Развитие ВЭД": "business_products",
    "Дебетовые карты Delivery" : "business_products"

}

# Alias for explicit naming in recommendation code.
PROJECT_MAPPING = PROJECT_GROUP

