import datetime
from odoo import fields, models, api
from odoo.exceptions import ValidationError


class To_Do_App(models.Model):
    _name='to.do'
    _description ='list of what to do'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name=fields.Char(required=1)
    assigned_to=fields.Many2many('res.partner')
    description =fields.Char()
    due_date=fields.Date()
    status = fields.Selection([
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('closed','Closed')
    ], string='Status', default='new')
    is_late =fields.Boolean()
    timesheets=fields.One2many('time.sheets','task')
    estimated_time=fields.Float(string="Total Time (hours)", digits=(4, 2) ,required=1)
    remaining_time = fields.Float(string="Remaining Time (hours)",compute="_compute_remaining_time",store=True)
    time_over = fields.Boolean(string="Time Used Up", compute="_compute_time_over", store=True)
    can_edit_fields = fields.Boolean(compute='_compute_edit_rights')
    ref=fields.Char(default='New',readonly=1)
    active=fields.Boolean(default=1)

    def status_new(self):
        for rec in self:
            rec.status='new'

    def status_in_progress(self):
        for rec in self:
            rec.status='in_progress'

    def status_complete(self):
        for rec in self:
            rec.status='completed'

    def status_closed(self):
        for rec in self:
            rec.status='closed'

    @api.constrains('estimated_time')
    def _check_time_format(self):
        for rec in self:
            hours = int(rec.estimated_time)
            minutes_fraction = rec.estimated_time - hours
            minutes = round(minutes_fraction * 100)
            if minutes >= 60:
                raise ValidationError("Please enter time in decimal format. Example: 1.5 for 1 hour 30 minutes.")

    @api.constrains('estimated_time')
    def _check_time_positive(self):
        for rec in self:
            if rec.estimated_time < 0:
                raise ValidationError("Time must be positive.")


    @api.depends('timesheets.time', 'estimated_time')
    def _compute_remaining_time(self):
        template = self.env.ref('TO_DO.email_template_time_over', raise_if_not_found=False)
        for rec in self:
            total_logged = sum(rec.timesheets.mapped('time'))
            remaining = rec.estimated_time - total_logged
            rec.remaining_time = max(remaining, 0.0)

            if remaining <= 0:
                    # Send email if assigned and template is available
                    if template and rec.assigned_to and rec.assigned_to.email:
                        template.send_mail(rec.id, force_send=True)


    @api.depends('remaining_time')
    def _compute_time_over(self):
        for rec in self:
            rec.time_over = rec.remaining_time <= 0

    @api.model
    def late_tasks(self):
        today=datetime.date.today()
        tasks=self.search([])
        for rec in tasks:
            if (today > rec.due_date and rec.status not in ('completed','closed')) :
                rec.is_late=True
            else:
                rec.is_late=False

    def assign_to_wizard(self):
        action = self.env.ref('TO_DO.assigned_tasks_wizard_action_rec').read()[0]
        return {
            **action,
            'context': {
                'default_assign_tasks': [(6, 0, self.ids)],
            }
        }

    @api.model
    def create(self, vals):
        res = super().create(vals)
        if res.ref=='New':
            res.ref=self.env['ir.sequence'].next_by_code('to_do_seq')
        return res

    # def write(self, vals):
    #     # Bypass all checks for managers
    #     if self.env.user.has_group('TO_DO.manager_group_id'):
    #         return super().write(vals)
    #     # Restrict normal users
    #     for rec in self:
    #         if self.env.user.partner_id not in rec.assigned_to:
    #             raise ValidationError("You can only modify your assigned tasks.")
    #         if 'status' in vals and vals['status'] != 'completed':
    #             raise ValidationError("You can only mark the task as completed.")
    #     return super().write(vals)



    @api.depends('assigned_to', 'status')
    def _compute_edit_rights(self):
        for rec in self:
            rec.can_edit_fields = self.env.user.partner_id in rec.assigned_to


class Timesheets(models.Model):
    _name = 'time.sheets'
    _description = 'timesheets of the tasks'
    _rec_name = 'id'

    task = fields.Many2one('to.do')
    date = fields.Date()
    description = fields.Text(required=True)
    time = fields.Float(string="Time (hours)", digits=(4, 2),required=1)

    @api.constrains('time')
    def _check_time_positive(self):
        for rec in self:
            if rec.time < 0:
                raise ValidationError("Time must be positive.")

    @api.constrains('time')
    def _check_time_format(self):
        for rec in self:
            hours = int(rec.time)
            minutes_fraction = rec.time - hours
            minutes = round(minutes_fraction * 100)
            if minutes >= 60:
                raise ValidationError("Please enter time in decimal format. Example: 1.5 for 1 hour 30 minutes.")

    @api.constrains('time', 'task')
    def check_total_timesheets(self):
        for rec in self:
            if rec.task:
                total_time = sum(rec.task.timesheets.mapped('time'))
                if total_time > rec.task.estimated_time:
                    raise ValidationError("You have exceeded the total estimated time for this task.")





