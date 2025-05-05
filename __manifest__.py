{
    'name': 'TO DO',
    'author': 'Abdulrahman Maher',
    'version': '18.0.0.1.0',
    'depends': ['base','sale_management','account','mail','contacts','web'],
    'data': [
        'security/ir.model.access.csv',
        # 'security/security.xml',
        'data/seq.xml',
        'views/to_do_base_menu.xml',
        'views/to_do_view.xml',
        'views/res_partner.xml',
        'wizards/assigned_tasks_wizard.xml',
        'data/mail_template.xml',
        'reports/to_do_report.xml'
    ],
    'category': '',
    'license': 'LGPL-3',
    'assets': {
        'web.assets_backend': [
        ]
    },
    'application': True
}