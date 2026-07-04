# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class SmartFlowPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'smartflow_project_count' in counters:
            partner = request.env.user.partner_id.commercial_partner_id
            values['smartflow_project_count'] = request.env['project.project'].sudo().search_count([
                ('partner_id', 'child_of', partner.id),
                ('is_smartflow_project', '=', True),
            ])
        return values

    @http.route(['/my/smartflow'], type='http', auth='user', website=True)
    def portal_smartflow_projects(self, **kw):
        partner = request.env.user.partner_id.commercial_partner_id
        projects = request.env['project.project'].sudo().search([
            ('partner_id', 'child_of', partner.id),
            ('is_smartflow_project', '=', True),
        ], order='id desc')
        return request.render('smartflow_pm.portal_smartflow_projects', {'projects': projects})

    @http.route(['/my/smartflow/<int:project_id>'], type='http', auth='user', website=True)
    def portal_smartflow_project(self, project_id, **kw):
        partner = request.env.user.partner_id.commercial_partner_id
        project = request.env['project.project'].sudo().search([
            ('id', '=', project_id),
            ('partner_id', 'child_of', partner.id),
            ('is_smartflow_project', '=', True),
        ], limit=1)
        if not project:
            return request.redirect('/my')
        reports = request.env['smartflow.weekly.report'].sudo().search([('project_id', '=', project.id), ('state', 'in', ['approved', 'sent'])], order='week_end desc')
        pendings = request.env['smartflow.pending'].sudo().search([('project_id', '=', project.id), ('state', '!=', 'done')])
        return request.render('smartflow_pm.portal_smartflow_project', {
            'project': project,
            'reports': reports,
            'pendings': pendings,
        })
