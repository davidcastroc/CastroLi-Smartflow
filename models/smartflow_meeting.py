# -*- coding: utf-8 -*-
from odoo import fields, models


class SmartFlowMeeting(models.Model):
    _name = 'smartflow.meeting'
    _description = 'SmartFlow Meeting Minute'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'meeting_date desc, id desc'

    name = fields.Char(required=True, tracking=True)
    project_id = fields.Many2one('project.project', required=True, ondelete='cascade', tracking=True)
    meeting_date = fields.Datetime(default=fields.Datetime.now, tracking=True)
    attendee_ids = fields.Many2many('res.partner', string='Participantes')
    agenda = fields.Html(string='Agenda')
    agreements = fields.Html(string='Acuerdos')
    next_steps = fields.Html(string='Próximos pasos')
    recording_url = fields.Char(string='Grabación / enlace')
    state = fields.Selection([('draft', 'Borrador'), ('confirmed', 'Confirmada')], default='draft', tracking=True)

    def action_confirm(self):
        self.write({'state': 'confirmed'})
