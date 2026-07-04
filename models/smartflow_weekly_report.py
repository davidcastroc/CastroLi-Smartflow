# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SmartFlowWeeklyReport(models.Model):
    _name = 'smartflow.weekly.report'
    _description = 'SmartFlow Weekly Report'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'week_end desc, id desc'

    name = fields.Char(default=lambda self: _('Nuevo'), copy=False, readonly=True, tracking=True)
    project_id = fields.Many2one('project.project', required=True, tracking=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', string='Cliente', related='project_id.partner_id', store=True, readonly=False)
    responsible_id = fields.Many2one('res.users', string='Responsable', default=lambda self: self.env.user, tracking=True)
    phase_id = fields.Many2one('smartflow.phase', string='Fase actual', tracking=True)
    week_start = fields.Date(string='Inicio semana', required=True, tracking=True)
    week_end = fields.Date(string='Fin semana', required=True, tracking=True)
    week_number = fields.Integer(string='Semana #')
    expected_progress = fields.Float(string='Avance esperado %', tracking=True)
    real_progress = fields.Float(string='Avance real %', tracking=True)
    status = fields.Selection([
        ('green', 'Verde'),
        ('yellow', 'Amarillo'),
        ('red', 'Rojo'),
    ], compute='_compute_status', store=True, string='Semáforo')
    phase_objective = fields.Text(string='Objetivo de la fase')
    weekly_advances = fields.Html(string='Avances de esta semana')
    highlighted_issues = fields.Html(string='Incidencias destacadas')
    corrective_actions = fields.Html(string='Acciones correctivas tomadas')
    next_steps = fields.Html(string='Próximos pasos')
    general_observations = fields.Html(string='Observaciones generales')
    quick_notes = fields.Text(string='Notas rápidas para redacción')
    state = fields.Selection([
        ('draft', 'Borrador'),
        ('review', 'En revisión'),
        ('approved', 'Aprobado'),
        ('sent', 'Enviado'),
        ('cancelled', 'Cancelado'),
    ], default='draft', tracking=True)
    pending_ids = fields.One2many('smartflow.pending', 'report_id', string='Pendientes creados')
    attachment_count = fields.Integer(compute='_compute_attachment_count')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Nuevo')) == _('Nuevo'):
                vals['name'] = self.env['ir.sequence'].next_by_code('smartflow.weekly.report') or _('Nuevo')
        records = super().create(vals_list)
        for report in records:
            report._sync_project_progress()
        return records

    def write(self, vals):
        res = super().write(vals)
        if {'real_progress', 'expected_progress', 'phase_id'} & set(vals):
            for report in self:
                report._sync_project_progress()
        return res

    @api.onchange('phase_id')
    def _onchange_phase_id(self):
        if self.phase_id and not self.phase_objective:
            self.phase_objective = self.phase_id.objective

    @api.onchange('project_id')
    def _onchange_project_id(self):
        if self.project_id:
            self.phase_id = self.project_id.smartflow_phase_id
            self.responsible_id = self.project_id.smartflow_pm_id or self.env.user
            self.expected_progress = self.project_id.smartflow_expected_progress
            self.real_progress = self.project_id.smartflow_real_progress
            if self.phase_id:
                self.phase_objective = self.phase_id.objective

    @api.depends('expected_progress', 'real_progress')
    def _compute_status(self):
        for report in self:
            diff = (report.expected_progress or 0.0) - (report.real_progress or 0.0)
            if diff <= 0:
                report.status = 'green'
            elif diff <= 15:
                report.status = 'yellow'
            else:
                report.status = 'red'

    def _sync_project_progress(self):
        for report in self:
            if report.project_id:
                vals = {
                    'smartflow_expected_progress': report.expected_progress,
                    'smartflow_phase_id': report.phase_id.id,
                }
                report.project_id.write(vals)

    def _compute_attachment_count(self):
        Attachment = self.env['ir.attachment']
        for report in self:
            report.attachment_count = Attachment.search_count([('res_model', '=', self._name), ('res_id', '=', report.id)])

    def action_submit_review(self):
        self.write({'state': 'review'})

    def action_approve(self):
        self.write({'state': 'approved'})

    def action_mark_sent(self):
        self.write({'state': 'sent'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref('smartflow_pm.action_report_smartflow_weekly').report_action(self)

    def action_create_pending_from_next_steps(self):
        for report in self:
            if not report.project_id:
                raise UserError(_('Debe seleccionar un proyecto.'))
            self.env['smartflow.pending'].create({
                'name': _('Pendiente desde %s') % report.name,
                'project_id': report.project_id.id,
                'report_id': report.id,
                'description': report.next_steps or '',
                'owner_type': 'client',
                'state': 'pending',
            })
