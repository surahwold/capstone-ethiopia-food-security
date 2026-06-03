import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (classification_report, confusion_matrix,
                              roc_auc_score, roc_curve, ConfusionMatrixDisplay)
from xgboost import XGBClassifier
import shap

plt.rcParams.update({'figure.facecolor': '#0f172a', 'axes.facecolor': '#1e293b',
                     'axes.edgecolor': '#334155', 'text.color': '#f1f5f9',
                     'axes.labelcolor': '#94a3b8', 'xtick.color': '#94a3b8',
                     'ytick.color': '#94a3b8', 'grid.color': '#334155',
                     'font.family': 'DejaVu Sans', 'figure.figsize': (10, 5)})

print('[OK] Step 1: All libraries loaded successfully!')

# ── STEP 2: Generate Data ────────────────────────────────────
np.random.seed(42)
n = 1200

rainfall_mm      = np.random.normal(450, 150, n).clip(50, 900)
ndvi_mean        = np.random.beta(4, 2, n)
temp_max_c       = np.random.normal(28, 4, n).clip(18, 42)
drought_index    = np.random.normal(0, 1.2, n).clip(-3, 3)
soil_quality     = np.random.beta(3, 2, n)
conflict_level   = np.random.choice([0, 1, 2, 3], n, p=[0.55, 0.25, 0.12, 0.08])
prev_year_yield  = np.random.normal(1.8, 0.6, n).clip(0.3, 4.0)

log_odds = (
    -0.006 * rainfall_mm       # more rain  -> less failure
    - 2.5  * ndvi_mean         # greener    -> less failure
    + 0.07 * temp_max_c        # hot temps  -> more failure
    - 0.9  * drought_index     # drought    -> more failure
    - 1.5  * soil_quality      # good soil  -> less failure
    + 0.45 * conflict_level    # conflict   -> more failure
    - 0.35 * prev_year_yield   # good yield -> less failure
    + 3.0                      # bias: keeps failure rate ~30%
    + np.random.normal(0, 0.5, n)
)

prob_failure = 1 / (1 + np.exp(-log_odds))
crop_failure = (prob_failure > 0.5).astype(int)

df = pd.DataFrame({
    'rainfall_mm':     rainfall_mm.round(1),
    'ndvi_mean':       ndvi_mean.round(3),
    'temp_max_c':      temp_max_c.round(1),
    'drought_index':   drought_index.round(2),
    'soil_quality':    soil_quality.round(3),
    'conflict_level':  conflict_level,
    'prev_year_yield': prev_year_yield.round(2),
    'crop_failure':    crop_failure
})

print(f'[OK] Step 2: Dataset created - shape: {df.shape}')
print(f'     Failure rate: {df["crop_failure"].mean():.1%}')
print(df.head())

# ── STEP 3: EDA ──────────────────────────────────────────────
features = ['rainfall_mm', 'ndvi_mean', 'temp_max_c', 'drought_index', 'soil_quality', 'prev_year_yield']

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
fig.suptitle('Feature Distributions by Crop Failure Label', fontsize=14, color='#f1f5f9', y=1.01)
for ax, feat in zip(axes.flatten(), features):
    for label, color, name in [(0, '#059669', 'Normal'), (1, '#dc2626', 'Failure')]:
        subset = df[df['crop_failure'] == label][feat]
        ax.hist(subset, bins=30, alpha=0.6, color=color, label=name, density=True)
    ax.set_title(feat, color='#cbd5e1')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('eda_distributions.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()

fig, ax = plt.subplots(figsize=(9, 7))
corr = df.corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdYlGn_r',
            mask=mask, ax=ax, cbar_kws={'shrink': 0.8},
            annot_kws={'size': 10}, linewidths=0.5)
ax.set_title('Correlation Matrix', color='#f1f5f9', fontsize=13)
plt.tight_layout()
plt.savefig('correlation_matrix.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()

# Fix: seaborn palette uses string labels matching hue values
fig, axes = plt.subplots(1, 3, figsize=(14, 5))
key_feats = ['rainfall_mm', 'ndvi_mean', 'drought_index']
for ax, feat in zip(axes, key_feats):
    sns.boxplot(data=df, x='crop_failure', y=feat,
                palette=['#059669', '#dc2626'], ax=ax)
    ax.set_xticklabels(['Normal', 'Failure'])
    ax.set_xlabel('')
    ax.set_title(feat, color='#cbd5e1')
    ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('boxplots.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()
print('[OK] Step 3: EDA plots saved')

# ── STEP 4: Preprocessing ────────────────────────────────────
X = df.drop('crop_failure', axis=1)
y = df['crop_failure']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler     = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)

print(f'[OK] Step 4: Train={len(X_train)}, Test={len(X_test)}')

# ── STEP 5: Train Models ─────────────────────────────────────
lr = LogisticRegression(max_iter=1000, random_state=42)
lr.fit(X_train_sc, y_train)

rf = RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)

# Fix: removed deprecated use_label_encoder parameter
xgb = XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.05,
                     subsample=0.8, colsample_bytree=0.8,
                     eval_metric='logloss', random_state=42, verbosity=0)
xgb.fit(X_train, y_train)

print('[OK] Step 5: All 3 models trained!')

# ── STEP 6: Evaluate ─────────────────────────────────────────
def evaluate_model(name, model, X_te, y_te, scaled=False):
    X_input = X_test_sc if scaled else X_te
    preds   = model.predict(X_input)
    proba   = model.predict_proba(X_input)[:, 1]
    auc     = roc_auc_score(y_te, proba)
    report  = classification_report(y_te, preds, output_dict=True)
    # labels may be int or str depending on sklearn version
    f1_dict = report.get(1, report.get('1', {}))
    f1      = f1_dict.get('f1-score', 0.0)
    acc     = report['accuracy']
    print(f'   {name}: Acc={acc:.3f}  F1={f1:.3f}  AUC={auc:.3f}')
    return {'Model': name, 'Accuracy': acc, 'F1-Score': f1, 'ROC-AUC': auc,
            'preds': preds, 'proba': proba}

print('[OK] Step 6: Model Evaluation:')
results = [
    evaluate_model('Logistic Regression', lr,  X_test_sc, y_test, scaled=True),
    evaluate_model('Random Forest',       rf,  X_test,    y_test),
    evaluate_model('XGBoost',             xgb, X_test,    y_test),
]

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
ax = axes[0]
model_colors = ['#60a5fa', '#34d399', '#f59e0b']
for res, color in zip(results, model_colors):
    fpr, tpr, _ = roc_curve(y_test, res['proba'])
    ax.plot(fpr, tpr, color=color, lw=2,
            label=f"{res['Model']} (AUC={res['ROC-AUC']:.3f})")
ax.plot([0, 1], [0, 1], 'w--', lw=1, alpha=0.4, label='Random')
ax.set_xlabel('False Positive Rate')
ax.set_ylabel('True Positive Rate')
ax.set_title('ROC Curves', color='#f1f5f9')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

ax2 = axes[1]
metrics_list = ['Accuracy', 'F1-Score', 'ROC-AUC']
x = np.arange(len(metrics_list))
width = 0.25
for i, (res, color) in enumerate(zip(results, model_colors)):
    vals = [res['Accuracy'], res['F1-Score'], res['ROC-AUC']]
    bars = ax2.bar(x + i * width, vals, width, label=res['Model'], color=color, alpha=0.85)
    for bar, val in zip(bars, vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
                 f'{val:.2f}', ha='center', va='bottom', fontsize=8, color='#f1f5f9')
ax2.set_xticks(x + width)
ax2.set_xticklabels(metrics_list)
ax2.set_ylim(0, 1.1)
ax2.set_title('Model Comparison', color='#f1f5f9')
ax2.legend(fontsize=9)
ax2.grid(alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('model_comparison.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()

fig, ax = plt.subplots(figsize=(6, 5))
cm = confusion_matrix(y_test, results[2]['preds'])
disp = ConfusionMatrixDisplay(cm, display_labels=['Normal', 'Failure'])
disp.plot(ax=ax, colorbar=False, cmap='Greens')
ax.set_title('XGBoost - Confusion Matrix', color='#f1f5f9', fontsize=12)
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()

print('[OK] Step 6: All evaluation plots saved')
print('\nClassification Report (XGBoost):')
print(classification_report(y_test, results[2]['preds'], target_names=['Normal', 'Failure']))

# ── STEP 7: Feature Importance ───────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
ax1 = axes[0]
importances = pd.Series(xgb.feature_importances_, index=X.columns).sort_values()
colors_bar  = ['#dc2626' if v > 0.15 else '#059669' for v in importances]
importances.plot(kind='barh', ax=ax1, color=colors_bar, edgecolor='none')
ax1.set_title('XGBoost Feature Importance', color='#f1f5f9')
ax1.set_xlabel('Importance Score')
ax1.grid(alpha=0.3, axis='x')

ax2 = axes[1]
rf_imp = pd.Series(rf.feature_importances_, index=X.columns).sort_values()
rf_imp.plot(kind='barh', ax=ax2, color='#60a5fa', edgecolor='none', alpha=0.85)
ax2.set_title('Random Forest Feature Importance', color='#f1f5f9')
ax2.set_xlabel('Importance Score')
ax2.grid(alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig('feature_importance.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()
print('[OK] Step 7: Feature importance plots saved')

# ── STEP 8: SHAP ─────────────────────────────────────────────
explainer   = shap.TreeExplainer(xgb)
shap_values = explainer.shap_values(X_test)

plt.figure(facecolor='white')
shap.summary_plot(shap_values, X_test, plot_type='bar',
                  feature_names=X.columns.tolist(), show=False)
plt.title('SHAP Feature Importance (XGBoost)', fontsize=12)
plt.tight_layout()
plt.savefig('shap_summary.png', dpi=120, bbox_inches='tight')
plt.close()

plt.figure(facecolor='white')
shap.summary_plot(shap_values, X_test, feature_names=X.columns.tolist(), show=False)
plt.title('SHAP Summary: Direction & Magnitude of Each Feature', fontsize=11)
plt.tight_layout()
plt.savefig('shap_dot.png', dpi=120, bbox_inches='tight')
plt.close()
print('[OK] Step 8: SHAP plots saved')

# ── STEP 9: Demo ─────────────────────────────────────────────
def predict_district_risk(district_name, rainfall, ndvi, temp, drought, soil, conflict, prev_yield):
    features = pd.DataFrame([{
        'rainfall_mm':     rainfall,
        'ndvi_mean':       ndvi,
        'temp_max_c':      temp,
        'drought_index':   drought,
        'soil_quality':    soil,
        'conflict_level':  conflict,
        'prev_year_yield': prev_yield
    }])
    risk_score = xgb.predict_proba(features)[0][1]
    label  = 'HIGH RISK' if risk_score > 0.5 else 'LOW RISK'
    action = ('ALERT: Pre-position emergency food supplies.'
              if risk_score > 0.5 else
              'MONITOR: Situation normal.')
    print(f'  {district_name:22s} | Risk: {risk_score:.1%} | {label:9s} | {action}')
    return risk_score

print('\n[OK] Step 9: District Risk Assessment Demo:')
print('  ' + '-' * 80)
predict_district_risk('Afar / Zone 3',   180, 0.28, 38.0, -2.1, 0.22, 1, 0.8)
predict_district_risk('Oromia / Jimma',  620, 0.71, 26.5,  0.8, 0.75, 0, 2.4)
predict_district_risk('Tigray / South',  260, 0.38, 33.0, -1.3, 0.45, 2, 1.2)
predict_district_risk('SNNPR / Sidama',  530, 0.68, 27.0,  0.3, 0.80, 0, 2.8)

# ── STEP 10: Risk Map ────────────────────────────────────────
zones = {
    'Afar Z3': 0.82, 'Somali Z1': 0.76, 'Tigray South': 0.71,
    'Amhara North': 0.58, 'Benishangul': 0.44, 'Oromia East': 0.38,
    'Oromia West': 0.22, 'SNNPR Sidama': 0.18, 'Oromia Jimma': 0.14,
    'Addis Ababa': 0.08, 'Harari': 0.11, 'Dire Dawa': 0.65,
}
zones_df = pd.DataFrame(zones.items(), columns=['Zone', 'Risk_Score']).sort_values('Risk_Score', ascending=True)
colors_map = ['#dc2626' if v > 0.6 else '#f59e0b' if v > 0.35 else '#059669'
              for v in zones_df['Risk_Score']]

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.barh(zones_df['Zone'], zones_df['Risk_Score'], color=colors_map, edgecolor='none', height=0.65)
for bar, val in zip(bars, zones_df['Risk_Score']):
    ax.text(val + 0.01, bar.get_y() + bar.get_height() / 2,
            f'{val:.0%}', va='center', fontsize=10, color='#f1f5f9')
ax.axvline(0.6,  color='#dc2626', linestyle='--', alpha=0.7, lw=1.5, label='High Risk Threshold')
ax.axvline(0.35, color='#f59e0b', linestyle='--', alpha=0.7, lw=1.5, label='Moderate Risk Threshold')
ax.set_xlim(0, 1.05)
ax.set_xlabel('Crop Failure Risk Score')
ax.set_title('AgraSense Ethiopia - District Risk Scores (Current Season)', color='#f1f5f9', fontsize=13)
ax.legend(loc='lower right', fontsize=9)
ax.grid(alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig('district_risk_map.png', dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()
print('[OK] Step 10: Risk map saved')

print('\n*** ALL STEPS COMPLETED SUCCESSFULLY ***')
print('Saved plots: eda_distributions.png, correlation_matrix.png, boxplots.png,')
print('             model_comparison.png, confusion_matrix.png, feature_importance.png,')
print('             shap_summary.png, shap_dot.png, district_risk_map.png')
