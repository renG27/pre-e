# -*- coding: utf-8 -*-
from odoo import api, fields, models

class PurchaseRequest(models.Model):
    _inherit = "purchase.request"

    @api.depends("line_ids.purchase_state")
    def _compute_state(self):
        """
        Override the state computation to correctly handle our
        new 'partially' state on the lines.
        """
        for rec in self:
            if not rec.line_ids:
                rec.state = "draft"
                continue

            # If ALL lines are 'done' or 'cancel', the PR is 'done'.
            if all(
                line.purchase_state in ("done", "cancel") for line in rec.line_ids
            ):
                rec.state = "done"
            
            # If ANY line is 'partially', the PR is not 'done'.
            # We set it to 'approved' (which is the running state).
            elif any(line.purchase_state == "partially" for line in rec.line_ids):
                rec.state = "approved"
            
            # Otherwise, use the original module's logic for other states.
            elif any(
                line.purchase_state in ("draft", "sent", "to approve", "purchase")
                for line in rec.line_ids
            ):
                rec.state = "approved"
            
            else:
                # Fallback for any other case
                rec.state = "approved"