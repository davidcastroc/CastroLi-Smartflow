# -*- coding: utf-8 -*-
from odoo import fields, models


class SmartFlowBacklog(models.Model):
    _name = 'smartflow.backlog'
    _description = 'SmartFlow Backlog Item'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'moscow_priority, sequence, id'

    sequence = fields.Integer(default=10)
    name = fields.Char(string='Historia / Funcionalidad', required=True, tracking=True)
    project_id = fields.Many2one('project.project', required=True, ondelete='cascade', tracking=True)
    module_name = fields.Char(string='Módulo')
    moscow_priority = fields.Selection([('must', 'Debe tener'), ('should', 'Debería tener'), ('could', 'Podría tener'), ('wont', 'No tendrá por ahora')], default='must', string='Prioridad MoSCoW', tracking=True)
    estimated_hours = fields.Float(string='Horas estimadas')
    real_hours = fields.Float(string='Horas reales')
    sprint = fields.Char(string='Sprint')
    responsible_id = fields.Many2one('res.users', string='Responsable')
    task_id = fields.Many2one('project.task', string='Tarea Odoo')
    state = fields.Selection([('new', 'Nuevo'), ('ready', 'Listo'), ('progress', 'En progreso'), ('done', 'Hecho'), ('cancelled', 'Cancelado')], default='new', tracking=True)
    notes = fields.Html()

    def action_create_task(self):
        for item in self:
            if not item.task_id:
                task = self.env['project.task'].create({
                    'name': item.name,
                    'project_id': item.project_id.id,
                    'user_ids': [(6, 0, item.responsible_id.ids)] if item.responsible_id else False,
                    'allocated_hours': item.estimated_hours,
                    'description': item.notes or '',
                })
                item.task_id = task.id
