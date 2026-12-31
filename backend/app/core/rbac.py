MODULES = [
    ("DSH", "Dashboard & Analytics"),
    ("CAT", "Course Catalog & Categories"),
    ("CUR", "Curriculum & Course Builder"),
    ("VID", "Video Streaming & Media"),
    ("QIZ", "Quizzes & Assessments"),
    ("ORD", "Orders & Bakong KHQR"),
    ("ENR", "Enrollments & Students"),
    ("LRN", "Learning Player & Streaks"),
    ("CRT", "Certificates & Verification"),
    ("TGB", "Telegram Bot & Mini App"),
    ("INS", "Instructors & Payouts"),
    ("COM", "Announcements & Support"),
    ("RPT", "Reports & Analytics"),
    ("IAM", "Users & Permissions"),
    ("ADM", "Academy Settings & Ops"),
    ("NTF", "Notifications & Files"),
]

ACTION_LABELS = {
    "V": "View",
    "C": "Create",
    "U": "Update",
    "D": "Delete",
    "A": "Approve",
    "J": "Reject",
    "P": "Process",
    "R": "Revoke",
    "X": "Cancel/Refund",
    "E": "Export",
    "M": "Manage",
}

ALL_ACTIONS = "VCUDAJPRXEM"

ROLE_DEFINITIONS = [
    ("SA", "Super Administrator", "Full platform, security, integration, backup, RBAC, and emergency authority."),
    ("AD", "Academy Administrator", "Manages catalog, courses, instructors, enrollments, certificates, Telegram nudges, and reports."),
    ("FN", "Finance & Orders Officer", "Reviews KHQR orders, approves/rejects manual bank slips, processes refunds, coupons, and payouts."),
    ("IN", "Instructor", "Builds modules, lessons, and quizzes for assigned courses, uploads media, answers Q&A, views own course stats."),
    ("CM", "Content Moderator", "Reviews EN/KH copy, course reviews, discussions, FAQs, and approves publication."),
    ("SP", "Student Support Specialist", "Handles support tickets, views orders/enrollments, assists manual enrollments and certificates."),
    ("ST", "Student / Learner", "Browses catalog, checks out via KHQR/free/bank transfer, streams HLS lessons, takes quizzes, earns certs."),
]

DEFAULT_RBAC_MATRIX: dict[str, dict[str, str]] = {
    "SA": {
        "DSH": "V", "CAT": "VCUDM", "CUR": "VCUDPEM", "VID": "VCUDPM", "QIZ": "VCUDPM",
        "ORD": "VCUDAPXREM", "ENR": "VCUDPREM", "LRN": "V", "CRT": "VCUDPREM",
        "TGB": "VCUPM", "INS": "VCUDAPXEM", "COM": "VCUDPM", "RPT": "VCUDEM",
        "IAM": "VCUDREM", "ADM": "VCUDXPEM", "NTF": "VCUDPM",
    },
    "AD": {
        "DSH": "V", "CAT": "VCUDM", "CUR": "VCUDPEM", "VID": "VCUDPM", "QIZ": "VCUDPM",
        "ORD": "VCEM", "ENR": "VCUPREM", "LRN": "V", "CRT": "VCUDPREM",
        "TGB": "VCUPM", "INS": "VCUDM", "COM": "VCUDPM", "RPT": "VCUDEM",
        "IAM": "VCUREM", "ADM": "VUM", "NTF": "VCUPM",
    },
    "FN": {
        "DSH": "V", "CAT": "V", "CUR": "VE", "ORD": "VCUDAJPXREM", "ENR": "VE",
        "CRT": "V", "INS": "VCAJPXEM", "RPT": "VCUDEM", "ADM": "VCU", "NTF": "VC",
    },
    "IN": {
        "DSH": "V", "CAT": "V", "CUR": "VCUDPM", "VID": "VCP", "QIZ": "VCUDPM",
        "ENR": "V", "LRN": "VCU", "CRT": "V", "INS": "VE", "COM": "VCUP", "RPT": "V", "NTF": "VC",
    },
    "CM": {
        "DSH": "V", "CAT": "VCUM", "CUR": "VUPM", "VID": "V", "QIZ": "V",
        "LRN": "VUD", "COM": "VCUDPM", "NTF": "V",
    },
    "SP": {
        "DSH": "V", "CAT": "V", "CUR": "V", "ORD": "V", "ENR": "VCU",
        "LRN": "V", "CRT": "VE", "TGB": "V", "COM": "VCUPM", "NTF": "VC",
    },
    "ST": {
        "CAT": "VCUD", "VID": "VC", "QIZ": "VCP", "ORD": "VCX", "ENR": "V",
        "LRN": "VCUD", "CRT": "VE", "TGB": "VCD", "COM": "VCU", "NTF": "VC",
    },
}

STAFF_PORTAL_ROLES = {"SA", "AD", "FN", "IN", "CM", "SP"}
