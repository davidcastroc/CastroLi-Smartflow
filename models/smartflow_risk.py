# -*- coding: utf-8 -*-
from odoo import api, fields, models


class SmartFlowRisk(models.Model):
    _name = 'smartflow.risk'
    _description = 'SmartFlow Risk'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'score desc, id desc'

    name = fields.Char(required=True, tracking=True)
    project_id = fields.Many2one('project.project', required=True, ondelete='cascade', tracking=True)
    description = fields.Html()
    probability = fields.Selection([('1', 'Baja'), ('2', 'Media'), ('3', 'Alta')], default='2', tracking=True)
    impact = fields.Selection([('1', 'Bajo'), ('2', 'Medio'), ('3', 'Alto')], default='2', tracking=True)
    score = fields.Integer(compute='_compute_score', store=True)
    mitigation = fields.Html(string='Mitigación')
    owner_id = fields.Many2one('res.users', string='Responsable')
    state = fields.Selection([('open', 'Abierto'), ('mitigating', 'Mitigando'), ('closed', 'Cerrado')], default='open', tracking=True)

    @api.depends('probability', 'impact')
    def _compute_score(self):
        for risk in self:
            risk.score = int(risk.probability or 0) * int(risk.impact or 0)
