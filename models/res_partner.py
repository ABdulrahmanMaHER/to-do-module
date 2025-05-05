from odoo import fields, models, api

class Res_Partner(models.Model):
    _inherit = 'res.partner'

    tasks=fields.One2many('to.do','assigned_to')
