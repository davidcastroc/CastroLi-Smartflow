# -*- coding: utf-8 -*-
from odoo import fields, models


class SmartFlowPhase(models.Model):
    _name = 'smartflow.phase'
    _description = 'SmartFlow Phase'
    _order = 'sequence, id'

    name = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    color = fields.Integer(default=0)
    objective = fields.Text(string='Objetivo de la fase')
    active = fields.Boolean(default=True)
