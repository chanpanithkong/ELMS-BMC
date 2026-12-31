"""Accounting export mapping (ELMS has no general ledger; it exports balanced daily journal summaries).
gen.py verifies every example balances."""
from decimal import Decimal as D

COA = [
    ('1120', 'Bank - USD (ABA/ACLEDA)', 'asset', 'DR', False),
    ('1130', 'Bakong KHQR Clearing', 'asset', 'DR', False),
    ('1200', 'Accounts Receivable - Corporate', 'asset', 'DR', False),
    ('2100', 'Instructor Payouts Payable', 'liability', 'CR', False),
    ('2200', 'VAT Output Payable', 'liability', 'CR', False),
    ('4100', 'Course Tuition Revenue (NT)', 'revenue', 'CR', False),
    ('4200', 'Corporate Training Revenue (Taxable)', 'revenue', 'CR', False),
    ('4800', 'Promotional Coupon Discounts', 'revenue', 'DR', False),
    ('4900', 'Tuition Refunds & Returns', 'revenue', 'DR', False),
    ('5200', 'Instructor Revenue Share Expense', 'expense', 'DR', False),
    ('6400', 'Payment Gateway / Bank Fees', 'expense', 'DR', False),
    ('6890', 'KHR Rounding Differences', 'expense', 'DR', False),
]
NAME = {c: n for c, n, *_ in COA}

# (code, transaction, trigger / boundary, [(side, account, amount)], note)
P = [
    ('EX-01', 'Paid course purchase via Bakong KHQR (CRS-001)', 'ord.khqr.webhook — order paid + enrollment unlock in one transaction',
     [('Dr', '1130', '49.00'), ('Cr', '4100', '49.00')], 'USD 49.00 (KHR 200,900 at 4,100), NT 0% educational exempt.'),
    ('EX-02', 'KHQR purchase with 15% coupon KHMER15', 'ord.khqr.webhook — coupon redemption logged atomically',
     [('Dr', '1130', '41.65'), ('Dr', '4800', '7.35'), ('Cr', '4100', '49.00')], 'Gross 49.00 − 15% discount 7.35 = net USD 41.65 (KHR 170,800 rounded; +35 KHR diff).'),
    ('EX-03', 'KHR rounding difference adjustment (USD equiv)', 'Daily batch settlement export',
     [('Dr', '1130', '0.01'), ('Cr', '6890', '0.01')], 'Illustrative rounded gain: +35 KHR ÷ 4,100 ≈ USD 0.01.'),
    ('EX-04', 'Bakong KHQR settlement with bank fee (0.5%)', 'Bank statement settlement import',
     [('Dr', '1120', '48.75'), ('Dr', '6400', '0.25'), ('Cr', '1130', '49.00')], 'Illustrative 0.5% clearing fee = round(49.00 × 0.005, 2) = 0.25.'),
    ('EX-05', 'Manual bank transfer approved (ABA)', 'ord.proofs.approve — proof approved + enrollment unlocked',
     [('Dr', '1120', '35.00'), ('Cr', '4100', '35.00')], 'CRS-003 Data Analytics (USD 35.00 = KHR 143,500).'),
    ('EX-06', 'B2B corporate training order (VAT10 exclusive)', 'ord.orders.checkout / confirm — corporate invoice',
     [('Dr', '1200', '132.00'), ('Cr', '4200', '120.00'), ('Cr', '2200', '12.00')], 'Net 120.00 + 10% VAT 12.00 = USD 132.00 (KHR 541,200).'),
    ('EX-07', 'Corporate receivable collected by bank', 'Manual bank receipt recorded',
     [('Dr', '1120', '132.00'), ('Cr', '1200', '132.00')], 'Clears B2B receivable balance.'),
    ('EX-08', 'Full course refund processed', 'ord.refunds.process — order refunded + enrollment revoked',
     [('Dr', '4900', '49.00'), ('Cr', '1120', '49.00')], 'CRS-001 refund paid back via bank transfer.'),
    ('EX-09', 'Partial goodwill refund (access retained)', 'ord.refunds.process (revoke_enrollment = FALSE)',
     [('Dr', '4900', '10.00'), ('Cr', '1120', '10.00')], 'Approved by Finance Officer with reason.'),
    ('EX-10', 'Monthly instructor payout accrual (30% share)', 'ins.payouts.approve (M11 optional)',
     [('Dr', '5200', '157.29'), ('Cr', '2100', '157.29')], 'Net sales: 10×49.00 + 2×41.65 − 1×49.00 = 524.30 × 30% = 157.29.'),
    ('EX-11', 'Instructor payout settled by bank transfer', 'ins.payouts.pay (M11 optional)',
     [('Dr', '2100', '157.29'), ('Cr', '1120', '157.29')], 'Bank transfer reference saved on payout header.'),
    ('EX-12', 'Coupon-discounted CRS-003 purchase via KHQR', 'ord.khqr.webhook',
     [('Dr', '1130', '29.75'), ('Dr', '4800', '5.25'), ('Cr', '4100', '35.00')], 'USD 35.00 − 15% (5.25) = net USD 29.75.'),
]

def check():
    out = []
    for code, name, trig, lines, note in P:
        dr = sum(D(a) for s, _, a in lines if s == 'Dr')
        cr = sum(D(a) for s, _, a in lines if s == 'Cr')
        out.append((code, dr, cr, dr == cr and all(acc in NAME for _, acc, _ in lines)))
    return out
