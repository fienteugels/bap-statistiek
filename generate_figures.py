import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

COL_VROEG = '#2c7bb6'
COL_LAAT  = '#d7191c'
COL_BEIDE = '#1a9641'

plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
})

os.makedirs('graphics', exist_ok=True)

fb_vroeg  = pd.read_csv('data/feedback.csv')
fb_laat   = pd.read_csv('data/feedback_laat.csv')
fo_vroeg  = pd.read_csv('data/fouten.csv')
fo_laat   = pd.read_csv('data/fouten_laat.csv')
inv_vroeg = pd.read_csv('data/stapduur_vroeg.csv')
inv_laat  = pd.read_csv('data/stapduur_laat.csv')

def merge_fouten(fb, fo, form_name):
    """Merge feedback sessions with fouten, filling missing (0-error) sessions with 0."""
    sessions = fb[fb['form'] == form_name][['session_Id']]
    merged = sessions.merge(
        fo[fo['form'] == form_name][['session_Id', 'totaalFouten']],
        on='session_Id', how='left'
    ).fillna({'totaalFouten': 0})
    return merged['totaalFouten'].values

formA_rat = fb_vroeg[fb_vroeg['form']=='FormA']['rating'].values
formC_rat = fb_laat[fb_laat['form']=='FormC']['rating'].values
formB_rat = fb_laat[fb_laat['form']=='FormB']['rating'].values

formA_nps = fb_vroeg[fb_vroeg['form']=='FormA']['nps'].values
formC_nps = fb_laat[fb_laat['form']=='FormC']['nps'].values
formB_nps = fb_laat[fb_laat['form']=='FormB']['nps'].values

formA_fo  = merge_fouten(fb_vroeg, fo_vroeg, 'FormA')
formC_fo  = merge_fouten(fb_laat,  fo_laat,  'FormC')
formB_fo  = merge_fouten(fb_laat,  fo_laat,  'FormB')

formA_inv = inv_vroeg[inv_vroeg['form']=='FormA']['duur'].values
formC_inv = inv_laat[inv_laat['form']=='FormC']['duur'].values
formB_inv = inv_laat[inv_laat['form']=='FormB']['duur'].values

formB_vroeg_rat = fb_vroeg[fb_vroeg['form']=='FormB']['rating'].values
formB_vroeg_nps = fb_vroeg[fb_vroeg['form']=='FormB']['nps'].values
formB_vroeg_fo  = merge_fouten(fb_vroeg, fo_vroeg, 'FormB')

labels = ['Vroeg\n(Form A)', 'Laat\n(Form C)', 'Beide\n(Form B laat)']
colors = [COL_VROEG, COL_LAAT, COL_BEIDE]

# Figuur 1: Boxplots
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
fig.subplots_adjust(hspace=0.45, wspace=0.35)

datasets = [
    (axes[0,0], [formA_rat, formC_rat, formB_rat], 'Algemene beoordeling (1-5)', [0.8, 5.2]),
    (axes[0,1], [formA_nps, formC_nps, formB_nps], 'Net Promoter Score (0-10)',  [0, 10.5]),
    (axes[1,0], [formA_fo,  formC_fo,  formB_fo],  'Validatiefouten per sessie', None),
    (axes[1,1], [formA_inv, formC_inv, formB_inv],  'Totale invultijd (s)',       None),
]

for ax, data, title, ylim in datasets:
    bp = ax.boxplot(data, patch_artist=True, widths=0.5,
                    medianprops=dict(color='black', linewidth=2))
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_title(title)
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(labels)
    if ylim:
        ax.set_ylim(ylim[0], ylim[1])
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)

fig.suptitle('Vergelijking uitkomstmaten per testgroep', fontsize=12, fontweight='bold')
plt.savefig('graphics/boxplots-vergelijking.pdf', bbox_inches='tight')
plt.savefig('graphics/boxplots-vergelijking.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 1: boxplots-vergelijking')

# Figuur 2: Stapduur lijngrafieken
stap_B = {2:198, 3:265, 4:25, 5:20, 6:13, 7:21, 8:22, 9:11, 10:9}
stap_C = {2:291, 3:241, 4:117, 5:58, 6:36, 7:35, 8:25, 9:24, 10:48}
stappen = sorted(stap_B.keys())

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(stappen, [stap_B[s] for s in stappen], 'o-', color=COL_BEIDE,
        linewidth=2, markersize=6, label='Form B laat (gecombineerd)')
ax.plot(stappen, [stap_C[s] for s in stappen], 's--', color=COL_LAAT,
        linewidth=2, markersize=6, label='Form C (laat)')
ax.set_xlabel('Stap')
ax.set_ylabel('Gemiddelde doorlooptijd (s)')
ax.set_title('Gemiddelde doorlooptijd per stap -- late test')
ax.set_xticks(stappen)
ax.legend()
ax.yaxis.grid(True, linestyle='--', alpha=0.5)
ax.set_axisbelow(True)
plt.savefig('graphics/stapduur-laat.pdf', bbox_inches='tight')
plt.savefig('graphics/stapduur-laat.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 2: stapduur-laat')

# Figuur 3: NPS gestapeld staafdiagram
groepen   = ['Form A\n(vroeg)', 'Form B\n(vroeg)', 'Form B\n(laat)', 'Form C\n(laat)']
totalen   = [12, 13, 13, 13]
promotors = [8/12*100, 0/13*100, 2/13*100, 3/13*100]
passieven = [3/12*100, 6/13*100, 8/13*100, 9/13*100]
critics   = [1/12*100, 7/13*100, 3/13*100, 1/13*100]
nps_vals  = [42.9, -53.8, -7.7, 15.4]

fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(groepen))
w = 0.5
ax.bar(x, promotors, w, label='Promotors (9-10)', color='#2ca25f')
ax.bar(x, passieven, w, bottom=promotors, label='Passieven (7-8)', color='#99d8c9')
bottom2 = [p+s for p, s in zip(promotors, passieven)]
ax.bar(x, critics, w, bottom=bottom2, label='Criticasters (0-6)', color='#d7191c', alpha=0.8)

for i, nps in enumerate(nps_vals):
    ax.text(i, 103, 'NPS: {:+.1f}'.format(nps), ha='center', va='bottom',
            fontsize=9, fontweight='bold')

ax.set_xticks(x)
ax.set_xticklabels(groepen)
ax.set_ylabel('Percentage deelnemers (%)')
ax.set_title('NPS-verdeling per form en testmoment')
ax.set_ylim(0, 115)
ax.legend(loc='lower right', fontsize=8)
ax.yaxis.grid(True, linestyle='--', alpha=0.4)
ax.set_axisbelow(True)
plt.savefig('graphics/nps-verdeling.pdf', bbox_inches='tight')
plt.savefig('graphics/nps-verdeling.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 3: nps-verdeling')

# Figuur 4: Voltooiingsfunnel
funnel_B = [18, 12, 12, 12, 12, 12, 12, 12, 10, 1]
funnel_C = [17, 14, 13, 13, 13, 13, 13, 13, 13, 13]
staps_10 = list(range(1, 11))

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(staps_10, funnel_B, 'o-', color=COL_BEIDE, linewidth=2, markersize=6,
        label='Form B laat (gecombineerd)')
ax.plot(staps_10, funnel_C, 's--', color=COL_LAAT, linewidth=2, markersize=6,
        label='Form C (laat)')
ax.set_xlabel('Stap')
ax.set_ylabel('Aantal actieve sessies')
ax.set_title('Voltooiingsfunnel per stap -- late test')
ax.set_xticks(staps_10)
ax.set_ylim(0, 20)
ax.legend()
ax.yaxis.grid(True, linestyle='--', alpha=0.5)
ax.set_axisbelow(True)
plt.savefig('graphics/funnel-laat.pdf', bbox_inches='tight')
plt.savefig('graphics/funnel-laat.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 4: funnel-laat')

# Figuur 5: Form B voor- en natestresultaten (before/after)
med_bv = np.median(formB_vroeg_rat)
med_bl = np.median(formB_rat)
med_nv = np.median(formB_vroeg_nps)
med_nl = np.median(formB_nps)
med_fv = np.median(formB_vroeg_fo)
med_fl = np.median(formB_fo)

fig, axes = plt.subplots(1, 3, figsize=(10, 4.5))
fig.subplots_adjust(wspace=0.4)

panels = [
    (axes[0], [med_bv, med_bl], 'Mediane beoordeling (1-5)', (1, 5),    '{:.0f}'),
    (axes[1], [med_nv, med_nl], 'Mediaan NPS-score (0-10)',  (0, 10),   '{:.0f}'),
    (axes[2], [med_fv, med_fl], 'Mediaan validatiefouten',   (0, 6),    '{:.1f}'),
]

bar_labels = ['Vroeg', 'Laat']
bar_colors = [COL_VROEG, COL_BEIDE]

for ax, vals, title, ylim, fmt in panels:
    bars = ax.bar(bar_labels, vals, color=bar_colors, width=0.5, alpha=0.8)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + ylim[1]*0.03,
                fmt.format(val), ha='center', va='bottom', fontweight='bold', fontsize=10)
    ax.set_title(title)
    ax.set_ylim(ylim[0], ylim[1] * 1.15)
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)

fig.suptitle('Form B: evolutie vroege test → late test (medianen)', fontsize=12, fontweight='bold')
plt.savefig('graphics/formb-voor-na.pdf', bbox_inches='tight')
plt.savefig('graphics/formb-voor-na.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 5: formb-voor-na')

# Figuur 6: Mediaan validatiefouten per testgroep
med_fo = [np.median(formA_fo), np.median(formC_fo), np.median(formB_fo)]
bar_lbls = ['Vroeg\n(Form A)', 'Laat\n(Form C)', 'Beide\n(Form B laat)']

fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(bar_lbls, med_fo, color=colors, width=0.5, alpha=0.8)
for bar, val in zip(bars, med_fo):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
            '{:.1f}'.format(val), ha='center', va='bottom', fontweight='bold', fontsize=10)
ax.set_ylabel('Mediaan validatiefouten per sessie')
ax.set_title('Mediaan validatiefouten per testgroep')
ax.set_ylim(0, max(med_fo) * 1.35)
ax.yaxis.grid(True, linestyle='--', alpha=0.5)
ax.set_axisbelow(True)
plt.savefig('graphics/fouten-per-groep.pdf', bbox_inches='tight')
plt.savefig('graphics/fouten-per-groep.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 6: fouten-per-groep')

# Figuur 7: Form A vs Form B vroeg — vergelijking uitkomstmaten
formA_vroeg_rat = fb_vroeg[fb_vroeg['form']=='FormA']['rating'].values
formA_vroeg_nps = fb_vroeg[fb_vroeg['form']=='FormA']['nps'].values
formA_vroeg_fo  = merge_fouten(fb_vroeg, fo_vroeg, 'FormA')

med_Ar = np.median(formA_vroeg_rat)
med_An = np.median(formA_vroeg_nps)
med_Af = np.median(formA_vroeg_fo)
med_Br = np.median(formB_vroeg_rat)
med_Bn = np.median(formB_vroeg_nps)
med_Bf = np.median(formB_vroeg_fo)

fig, axes = plt.subplots(1, 3, figsize=(10, 4.5))
fig.subplots_adjust(wspace=0.4)

panels7 = [
    (axes[0], [med_Ar, med_Br], 'Mediane beoordeling (1-5)', (1, 5),  '{:.0f}'),
    (axes[1], [med_An, med_Bn], 'Mediaan NPS-score (0-10)',  (0, 10), '{:.0f}'),
    (axes[2], [med_Af, med_Bf], 'Mediaan validatiefouten',   (0, 6),  '{:.1f}'),
]
form_labels = ['Form A', 'Form B']
form_colors = [COL_VROEG, COL_BEIDE]

for ax, vals, title, ylim, fmt in panels7:
    bars = ax.bar(form_labels, vals, color=form_colors, width=0.5, alpha=0.8)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + ylim[1]*0.03,
                fmt.format(val), ha='center', va='bottom', fontweight='bold', fontsize=10)
    ax.set_title(title)
    ax.set_ylim(ylim[0], ylim[1] * 1.15)
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)

fig.suptitle('Vroege test: Form A vs Form B (medianen)', fontsize=12, fontweight='bold')
plt.savefig('graphics/forma-formb-vroeg.pdf', bbox_inches='tight')
plt.savefig('graphics/forma-formb-vroeg.png', bbox_inches='tight', dpi=150)
plt.close()
print('Figuur 7: forma-formb-vroeg')
print('Klaar.')
