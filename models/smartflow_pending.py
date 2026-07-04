# -*- coding: utf-8 -*-
from odoo import fields, models


class SmartFlowPending(models.Model):
    _name = 'smartflow.pending'
    _description = 'SmartFlow Pending Item'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, commitment_date asc, id desc'

    name = fields.Char(required=True, tracking=True)
    project_id = fields.Many2one('project.project', required=True, ondelete='cascade', tracking=True)
    report_id = fields.Many2one('smartflow.weekly.report', string='Reporte relacionado', ondelete='set null')
    description = fields.Html()
    owner_type = fields.Selection([('client', 'Cliente'), ('castro_li', 'Castro Li')], default='client', required=True, tracking=True)
    responsible_partner_id = fields.Many2one('res.partner', string='Responsable externo')
    responsible_user_id = fields.Many2one('res.users', string='Responsable interno')
    commitment_date = fields.Date(string='Fecha compromiso', tracking=True)
    priority = fields.Selection([('0', 'Baja'), ('1', 'Media'), ('2', 'Alta'), ('3', 'Crítica')], default='1', tracking=True)
    state = fields.Selection([('pending', 'Pendiente'), ('progress', 'En proceso'), ('done', 'Completado'), ('cancelled', 'Cancelado')], default='pending', tracking=True)

    def action_progress(self):
        self.write({'state': 'progress'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})
