from odoo import fields, models
from odoo.exceptions import ValidationError


class AssignedTasksWizard(models.TransientModel):
    _name = 'assigned.task.wizard'
    _description = 'Wizard to assign tasks to employees'

    assign_tasks = fields.Many2many('to.do', string="Selected Tasks", readonly=True)
    to_employee = fields.Many2one('res.partner', string="Assign To", required=True)

    def action_confirm(self):
        for task in self.assign_tasks:
            if task.status in ('completed', 'closed'):
                raise ValidationError(f"Task '{task.name}' is already completed or closed!")
            task.assigned_to = self.to_employee



