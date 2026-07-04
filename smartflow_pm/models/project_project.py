# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ProjectProject(models.Model):
    _inherit = 'project.project'

    is_smartflow_project = fields.Boolean(string='Proyecto SmartFlow', default=True)
    smartflow_code = fields.Char(string='Código SmartFlow', copy=False, readonly=True)
    smartflow_phase_id = fields.Many2one('smartflow.phase', string='Fase actual')
    smartflow_pm_id = fields.Many2one('res.users', string='PM responsable', default=lambda self: self.env.user)
    smartflow_sponsor_id = fields.Many2one('res.partner', string='Sponsor del cliente')
    smartflow_start_date = fields.Date(string='Fecha inicio')
    smartflow_target_date = fields.Date(string='Fecha fin estimada')
    smartflow_expected_progress = fields.Float(string='Avance esperado %', default=0.0)
    smartflow_real_progress = fields.Float(string='Avance real %', compute='_compute_smartflow_real_progress', store=True, readonly=False)
    smartflow_status = fields.Selection([
        ('green', 'Verde'),
        ('yellow', 'Amarillo'),
        ('red', 'Rojo'),
    ], string='Semáforo', compute='_compute_smartflow_status', store=True)
    smartflow_modules = fields.Text(string='Módulos incluidos')
    smartflow_objective = fields.Text(string='Objetivo general')
    smartflow_observations = fields.Text(string='Observaciones')

    smartflow_report_ids = fields.One2many('smartflow.weekly.report', 'project_id', string='Reportes semanales')
    smartflow_pending_ids = fields.One2many('smartflow.pending', 'project_id', string='Pendientes')
    smartflow_backlog_ids = fields.One2many('smartflow.backlog', 'project_id', string='Backlog')
    smartflow_risk_ids = fields.One2many('smartflow.risk', 'project_id', string='Riesgos')
    smartflow_meeting_ids = fields.One2many('smartflow.meeting', 'project_id', string='Actas/Reuniones')

    smartflow_report_count = fields.Integer(compute='_compute_smartflow_counts')
    smartflow_pending_open_count = fields.Integer(compute='_compute_smartflow_counts')
    smartflow_risk_open_count = fields.Integer(compute='_compute_smartflow_counts')
    smartflow_backlog_open_count = fields.Integer(compute='_compute_smartflow_counts')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('is_smartflow_project', True) and not vals.get('smartflow_code'):
                vals['smartflow_code'] = self.env['ir.sequence'].next_by_code('smartflow.project') or _('Nuevo')
        return super().create(vals_list)

    @api.depends('smartflow_report_ids.real_progress')
    def _compute_smartflow_real_progress(self):
        for project in self:
            latest_report = project.smartflow_report_ids.sorted(lambda r: (r.week_end or fields.Date.today(), r.id), reverse=True)[:1]
            if latest_report:
                project.smartflow_real_progress = latest_report.real_progress

    @api.depends('smartflow_expected_progress', 'smartflow_real_progress')
    def _compute_smartflow_status(self):
        for project in self:
            diff = (project.smartflow_expected_progress or 0.0) - (project.smartflow_real_progress or 0.0)
            if diff <= 0:
                project.smartflow_status = 'green'
            elif diff <= 15:
                project.smartflow_status = 'yellow'
            else:
                project.smartflow_status = 'red'

    def _compute_smartflow_counts(self):
        for project in self:
            project.smartflow_report_count = len(project.smartflow_report_ids)
            project.smartflow_pending_open_count = len(project.smartflow_pending_ids.filtered(lambda p: p.state != 'done'))
            project.smartflow_risk_open_count = len(project.smartflow_risk_ids.filtered(lambda r: r.state != 'closed'))
            project.smartflow_backlog_open_count = len(project.smartflow_backlog_ids.filtered(lambda b: b.state not in ('done', 'cancelled')))

    def action_smartflow_new_report(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Nuevo reporte semanal'),
            'res_model': 'smartflow.weekly.report',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_project_id': self.id,
                'default_partner_id': self.partner_id.id,
                'default_responsible_id': self.smartflow_pm_id.id or self.env.user.id,
                'default_phase_id': self.smartflow_phase_id.id,
                'default_expected_progress': self.smartflow_expected_progress,
                'default_real_progress': self.smartflow_real_progress,
            }
        }
