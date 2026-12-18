import glob
import os
import json
import numpy as np
import pandas as pd

base_path = '/ccc/workflash/cont003/n4h00001/n4h00001/25irene_AD_sulciMorpho/data'

with open(os.path.join(base_path, "sulci_regions_champollion_V1.json")) as f:
    d = json.load(f)

list_regions = [w.replace('.', '') for w in list(d['brain'].keys())]

for region in list(d['brain'].keys()):
    region_clean = region.replace('.', '')
    region_path = os.path.join(base_path, region_clean)

    if not os.path.exists(region_path):
        os.mkdir(region_path)

    print(f"\n=== Processing region: {region} ===")

    region_dfs = []   # store (df, suffix)

    for sulcus in d['brain'][region]:
        # Exclusion list
        if sulcus in [
            'S.R.sup._left', 'S.R.sup._right',
            'S.Or.l._left', 'S.Or.l._right',
            'S.GSM._right',
            'S.intraCing._left', 'S.intraCing._right'
        ]:
            continue

        sulcus_name, side = sulcus.split('_')
        sulcus_path = os.path.join(base_path, sulcus_name, side, f"{sulcus}.csv")
        print(f"Loading {sulcus_path}...")
        if not os.path.exists(sulcus_path):
            print(f"File not found, skipping.")
            continue

        df = pd.read_csv(sulcus_path)

        # Keep only if ≥ 37,800 rows (90% of the subjects when compared to 42,433)
        if len(df) < 37_800:
            print("Too small (<37,800 rows), skipping.")
            continue

        # suffix is the sulcus name
        suffix = sulcus.replace('.', '').replace('-', '')
        
        region_dfs.append((df, suffix))

    # If no valid sulci → skip region
    if len(region_dfs) == 0:
        print(f"No valid sulcus dataframe for {region}. Skipping.")
        continue

    print(f"{len(region_dfs)} dataframes retained for merging.")

    # --- MERGING STEP ---
    merged_df = region_dfs[0][0].copy()
    first_suffix = region_dfs[0][1]
    merged_df = merged_df.add_suffix(f"_{first_suffix}")
    merged_df = merged_df.rename(columns={f"IID_{first_suffix}": "IID",
                                          f"session_id_{first_suffix}": "session_id"})
    if len(region_dfs)>1:
        for df, suffix in region_dfs[1:]:
            df_ren = df.add_suffix(f"_{suffix}")

            # restore key names before merging
            df_ren = df_ren.rename(columns={f"IID_{suffix}": "IID",
                                        f"session_id_{suffix}": "session_id"})

            merged_df = merged_df.merge(df_ren, on=["IID", "session_id"], how="inner")

    # --- Drop rows with missing data ---
    merged_df = merged_df.dropna()
    print(f"Final shape: {merged_df.shape}")

    # --- Save result ---
    output_path = os.path.join(region_path, "sulci_morpho.csv")
    merged_df.to_csv(output_path, index=False)

    print(f"Saved merged sulcus morphology to:\n  {output_path}")



