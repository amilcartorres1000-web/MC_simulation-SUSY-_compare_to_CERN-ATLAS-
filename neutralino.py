# %% [markdown]
# # SUSY Anomaly Detection in ATLAS Open Data  Neutralino Search

# %% [markdown]
# `pip isntall uproot pandas numpy matplotlib scikit-learn seaborn ipykernel awkward-pandas akwark`

# %%
import uproot
f = uproot.open("Data/DAOD_PHYSLITE.38693863._000001.pool.root.1")
 
tree = f["CollectionTree"]


# %%
print(f.keys()) # check keys and tree
print(tree.keys()[:50])

# %% [markdown]
# ### imports

# %%
import uproot
import awkward as ak
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from glob import glob
from scipy.stats import ks_2samp, wasserstein_distance
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score

# %% [markdown]
# ### Variables I/O

# %%
INPUT_PATH = "Data/DAOD_PHYSLITE.38693863._000001.pool.root.1"
OUTPUT_CSV = "Data/mc_SUSY.csv"
MAX_EVENTS = 100000

# %%
import uproot
with uproot.open("Data/DAOD_PHYSLITE.38693863._000001.pool.root.1") as f:
    tree = f["CollectionTree"]
    for key in tree.keys():
        if "Jet" in key or "Electron" in key or "MET" in key:
            print(key)


# %% [markdown]
# ### Extract → Ignore b-tags → Flatten jets → made dataframe

# %%
def extract_vars(tree):
    jet_pt  = tree["AnalysisJetsAuxDyn.pt"].array(library="ak") / 1000.0  # MeV → GeV
    jet_eta = tree["AnalysisJetsAuxDyn.eta"].array(library="ak")
    n_jets = ak.sum(jet_pt > 30, axis=1)
    ht = ak.sum(jet_pt[jet_pt > 30], axis=1)
    
    n_bjets = ak.zeros_like(jet_pt[:, 0])
    
    #Leptones
    ele_pt  = tree["AnalysisElectronsAuxDyn.pt"].array(library="ak") / 1000.0
    ele_eta = tree["AnalysisElectronsAuxDyn.eta"].array(library="ak")
    
    #MET 
    met_px = tree["METAssoc_AnalysisMETAux./METAssoc_AnalysisMETAux.calpx"].array(library="ak")
    met_py = tree["METAssoc_AnalysisMETAux./METAssoc_AnalysisMETAux.calpy"].array(library="ak")
    met_nested = np.sqrt(met_px**2 + met_py**2)  # MET → MeV

    met_event = []
    for ev in ak.to_list(met_nested):
        flat = [x for sublist in ev for x in sublist] if len(ev) > 0 else []
        met_event.append(np.sum(flat))
    met_event = np.array(met_event) / 1000.0 
    
    j1_pt = ak.firsts(jet_pt)
    j2_pt = ak.where(ak.num(jet_pt) > 1, jet_pt[:, 1], np.nan)
    meff = met_event + ak.to_numpy(ht) + ak.to_numpy(ak.sum(ele_pt, axis=1))
    
    def inv_mass(pt, eta):
        if len(pt) < 2:
            return np.nan
        pt, eta = np.array(pt[:2]), np.array(eta[:2])
        theta = 2 * np.arctan(np.exp(-eta))
        E = pt / np.sin(theta)
        return np.sqrt(max(0.0, 2 * E[0]*E[1]*(1 - np.cos(theta[0]-theta[1]))))
    
    m_ll = [inv_mass(p, e) for p, e in zip(ak.to_list(ele_pt), ak.to_list(ele_eta))]
    dR_ll = [abs(e[0]-e[1]) if len(e) >= 2 else np.nan for e in ak.to_list(ele_eta)]
    
    df = pd.DataFrame({
        "m_ll": m_ll,
        "met": met_event,
        "n_jets": ak.to_numpy(n_jets),
        "n_bjets": ak.to_numpy(n_bjets),
        "ht": ak.to_numpy(ht),
        "meff": meff,
        "dR_ll": dR_ll,
        "j1_pt": ak.to_numpy(j1_pt),
        "j2_pt": ak.to_numpy(j2_pt)
    })
    
    return df

# %% [markdown]
# ### Save data

# %%
files = glob(INPUT_PATH)
dfs = []
for f in files:
    print("Reading:", f)
    with uproot.open(f) as fin:
        tree = fin["CollectionTree"]
        df = extract_vars(tree)
        dfs.append(df)
        if len(pd.concat(dfs)) > MAX_EVENTS:
            break

mc_df = pd.concat(dfs, ignore_index=True).dropna()
print("Extracted Events:", len(mc_df))
mc_df.to_csv(OUTPUT_CSV, index=False)
print(f"Save on {OUTPUT_CSV}")

# %% [markdown]
# ### Graphs

# %%
plt.figure(figsize=(7, 4))
plt.hist(mc_df["met"], bins=50, color="royalblue", alpha=0.7)
plt.xlabel("MET [GeV]")
plt.ylabel("Events")
plt.title("MET Distribution - SUSY MC (DAOD_PHYSLITE)")
plt.show()

# %%
# Data SUSY simulation
mc_df = pd.read_csv("Data/mc_SUSY.csv")

# our anomalies
data_df = pd.read_csv("Data/susy_candidates.csv")

# Variables 
vars_to_compare = ["met", "ht", "m_ll", "meff", "n_jets"]

# %% [markdown]
# ### Comparison 

# %%
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

vars_to_compare = ["met", "ht", "m_ll", "meff", "n_jets"]

scaler = StandardScaler()
combined = pd.concat([data_df[vars_to_compare], mc_df[vars_to_compare]], ignore_index=True)
scaled = scaler.fit_transform(combined)
data_scaled = scaled[:len(data_df)]
mc_scaled = scaled[len(data_df):]

data_scaled_df = pd.DataFrame(data_scaled, columns=vars_to_compare)
mc_scaled_df = pd.DataFrame(mc_scaled, columns=vars_to_compare)

for var in vars_to_compare:
    plt.figure(figsize=(6,4))
    plt.hist(mc_scaled_df[var], bins=50, alpha=0.6, label="SUSY MC", density=True)
    plt.hist(data_scaled_df[var], bins=50, alpha=0.6, label="Anomalías", density=True)
    plt.xlabel(var)
    plt.ylabel("Densidad")
    plt.legend()
    plt.title(f"Comparación {var} (normalizado)")
    plt.show()


# %% [markdown]
# ### Kolmogorov–Smirnov (KS) and Wasserstein distance

# %%
from scipy.stats import ks_2samp, wasserstein_distance

for var in vars_to_compare:
    ks_stat, ks_p = ks_2samp(data_df[var].dropna(), mc_df[var].dropna())
    wd = wasserstein_distance(data_df[var].dropna(), mc_df[var].dropna())
    print(f"{var}: KS p-value={ks_p:.3f}, Wasserstein={wd:.3f}")


# %%
print(len(data_df), len(mc_df))

# %% [markdown]
# <div class="alert alert-block alert-info">
# <b>data_df</b> our data y <b>mc_df</b> MOntercalo susy data
# </div>

# %%
sample_size_anomalies = 5000
sample_size_mc = len(mc_df)  # 1389, all DataFrame

anomalies_sample = data_df.sample(sample_size_anomalies, random_state=42)
mc_sample = mc_df.sample(sample_size_mc, random_state=42)

plt.figure(figsize=(8,6))
plt.scatter(mc_sample['ht'], mc_sample['met'], color='royalblue', alpha=0.5, label='SUSY MC')
plt.scatter(anomalies_sample['ht'], anomalies_sample['met'], color='orange', alpha=0.5, label='Anomalías reales')

plt.xlabel('HT [GeV]')
plt.ylabel('MET [GeV]')
plt.title('Comparison 2D: anomalous vs SUSY MC')
plt.legend()
plt.grid(True)
plt.show()

# %% [markdown]
# <div class="alert alert-block alert-success">
# <b>Result:</b>The comparison shows that the anomalous events exhibit higher MET and HT than simulated SUSY signals 
# </div>


