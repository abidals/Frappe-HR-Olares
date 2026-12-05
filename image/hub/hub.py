import frappe

no_cache = 1

APP_CARDS = [
    {
        "app": "erpnext",
        "title": "ERPNext",
        "description": "المحاسبة، المبيعات، المشتريات، المخزون، المشاريع والتصنيع.",
        "route": "/app",
        "accent": "#0f766e",
        "letter": "E",
    },
    {
        "app": "hrms",
        "title": "Frappe HR",
        "description": "الموظفون، الرواتب، الحضور، الإجازات، التوظيف والأداء.",
        "route": "/hrms",
        "accent": "#0369a1",
        "letter": "H",
    },
    {
        "app": "crm",
        "title": "Frappe CRM",
        "description": "العملاء المحتملون، الفرص، خط المبيعات والمتابعة.",
        "route": "/crm",
        "accent": "#7c3aed",
        "letter": "C",
    },
    {
        "app": "helpdesk",
        "title": "Frappe Helpdesk",
        "description": "تذاكر الدعم، اتفاقيات الخدمة، فرق الدعم وبوابة العملاء.",
        "route": "/helpdesk",
        "accent": "#dc2626",
        "letter": "D",
    },
    {
        "app": "wiki",
        "title": "Frappe Wiki",
        "description": "التوثيق الداخلي، إجراءات العمل وقواعد المعرفة.",
        "route": "/wiki-app",
        "accent": "#0ea5e9",
        "letter": "W",
    },
    {
        "app": "insights",
        "title": "Frappe Insights",
        "description": "لوحات المعلومات، الاستعلامات والتقارير التحليلية.",
        "route": "/insights",
        "accent": "#d97706",
        "letter": "I",
    },
]

DESK_CARD = {
    "app": "desk",
    "title": "Frappe Desk",
    "description": "كل التطبيقات والإعدادات والصلاحيات في مكان واحد.",
    "route": "/desk",
    "accent": "#334155",
    "letter": "F",
}


def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=%2Fhub"
        raise frappe.Redirect

    installed = set(frappe.get_installed_apps())
    cards = [card for card in APP_CARDS if card["app"] in installed]
    cards.append(DESK_CARD)

    context.cards = cards
    context.full_name = frappe.utils.get_fullname(frappe.session.user)
    context.current_user = frappe.session.user
    context.title = "Frappe Suite"
    return context
