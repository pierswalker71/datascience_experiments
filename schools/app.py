import marimo

__generated_with = "0.23.8"
app = marimo.App(width="medium", app_title="School grouping tool")


@app.cell
def _():
    import marimo as mo

    import io
    import json
    from pathlib import Path

    import numpy as np
    import pandas as pd

    import matplotlib.pyplot as plt
    import matplotlib.colors as colors
    import plotly.graph_objects as go

    import folium # for mapping


    return colors, folium, go, io, mo, np, pd, plt


@app.cell
def _(mo):
    mo.vstack([mo.md("# **School groupings app**"),mo.md("## **Piers Walker**")])
    return


@app.cell
def _():
    #if uploaded_df is None:
    #    mo.md("Upload a file to begin.")
    return


@app.cell
def _(info_about_schools_upload, local_athority_slider, mo, upload):
    mo.vstack([mo.md("## Load school data and gov data"),mo.md("---"),
        mo.hstack([
            mo.vstack([mo.md("**Load school data for clustering**"),
                      upload, 
                      local_athority_slider
                       ]),
            mo.vstack([mo.md("**Load gov school data for locations**"),
                       info_about_schools_upload
                       ])
         ])
    ])
    return


@app.cell
def _(
    best_text,
    cluster_number_chart,
    cluster_results_for_display,
    group_stats,
    group_summary_for_display,
    map,
    mo,
    optimisation_chart,
    pupil_weight_slider,
    run_optimisation_button,
    school_weight_slider,
    scores_chart,
    summary_text,
    target_number_groups_slider,
    uploaded_df_for_display,
):
    #UI

    mo.ui.tabs({
        'Location data': mo.vstack([
            mo.md("Processed data table"),
            uploaded_df_for_display
        ]),

        'Clustering': mo.vstack([
            # optimisation section
            mo.accordion({
                "Get suggested weights": mo.vstack([
                    mo.md("The target number of groups is used"),
                    run_optimisation_button,
                    optimisation_chart,
                    best_text
                ])
            }),

            mo.md("---"),

            # settings
            mo.md("## **Settings**"),
            target_number_groups_slider,
            pupil_weight_slider,
            school_weight_slider,

            mo.md("---"),

            summary_text,

            mo.md("---"),

            # results
            mo.md("## **Results**"),
            mo.md("**Map**"),
            map,

            mo.md("---"),

            mo.md("**Group stats**"),
            group_stats,
            cluster_number_chart,
            scores_chart,
            group_summary_for_display,

            mo.md("---"),

            mo.md("**School alocations**"),
            cluster_results_for_display
        ])
    })
    return


@app.cell
def _(mo):
    info_about_schools_upload = mo.ui.file(
        label="Upload Excel or CSV",
        multiple=False,
        filetypes=[".xlsx", ".xls", ".csv"],
    )
    return (info_about_schools_upload,)


@app.cell
def _(info_about_schools_upload, io, pd):
    info_about_schools = None

    if info_about_schools_upload.value:
        file_obj = info_about_schools_upload.value[0]
        name = getattr(file_obj, "name", "").lower()
        raw = file_obj.contents

        if raw:
            if name.endswith(".csv"):
                info_about_schools = pd.read_csv(io.BytesIO(raw))
            else:
                info_about_schools = pd.read_excel(io.BytesIO(raw))
    return (info_about_schools,)


@app.cell
def _():
    # info_about_schools = pd.read_csv(
    #     "edubasealldata20260604.csv",
    #     encoding="latin1",
    #     low_memory=False
    # )
    return


@app.cell
def _(pd):
    # clean school names
    import re
    from difflib import SequenceMatcher

    def clean_name(s):
        if pd.isna(s):
            return ""

        s = str(s).lower()

        # standardise common variants
        replacements = {
            "saint": "st",
            "st.": "st",
            " ce ": " church of england ",
            " c of e ": " church of england ",
            " rc ": " catholic ",
            " roman catholic ": " catholic ",
            #" infant school": " primary school",
            #" junior school": " primary school",
        }


        # pad with spaces so replacements in middle work more reliably
        s = f" {s} "

        for old, new in replacements.items():
            s = s.replace(old, new)

        # remove possessive 's
        s = re.sub(r"[’']s\b", "", s)

        # remove remaining apostrophes
        s = s.replace("’", "").replace("'", "")

        # remove punctuation
        s = re.sub(r"[^a-z0-9 ]", " ", s)

        # remove the word 'and'
        s = re.sub(r"\band\b", " ", s)

        # collapse spaces
        s = re.sub(r"\s+", " ", s).strip()

        return s


    def score_names(name_a, name_b):
        a = clean_name(name_a)
        b = clean_name(name_b)

        if not a or not b:
            return 0.0

        # full-string similarity
        seq_score = SequenceMatcher(None, a, b).ratio()

        # token overlap
        a_tokens = set(a.split())
        b_tokens = set(b.split())
        overlap_score = len(a_tokens & b_tokens) / max(len(a_tokens | b_tokens), 1)

        # substring bonus
        substring_bonus = 0.15 if (a in b or b in a) else 0.0

        # weighted score
        return 0.65 * seq_score + 0.35 * overlap_score + substring_bonus



    def best_match_school(name, candidate_names, min_score=0.55):
        best_candidate = None
        best_score = -1.0

        for candidate in candidate_names:
            score = score_names(name, candidate)
            if score > best_score:
                best_score = score
                best_candidate = candidate

        if best_score >= min_score:
            return best_candidate, best_score

        return None, best_score

    return best_match_school, clean_name


@app.cell
def _(pd):
    # Filter all school data to the specific local authority

    def get_la_schools(info_about_schools, local_authority):
        df = info_about_schools[
            info_about_schools["LA (name)"] == local_authority
        ].copy()

        df = df[
            ["EstablishmentName", "Postcode", "Easting", "Northing", "NumberOfPupils"]
        ]

        # ensure numeric 
        df["Easting"] = pd.to_numeric(df["Easting"], errors="coerce")
        df["Northing"] = pd.to_numeric(df["Northing"], errors="coerce")

        # remove invalid rows
        df = df.dropna(subset=["Easting", "Northing"]).copy()

        # drop duplicates
        df = df.drop_duplicates(subset=["EstablishmentName"])


        return df

    return (get_la_schools,)


@app.cell
def _(mo):
    local_athority_slider = mo.ui.dropdown(
            options=["Lambeth"],
            value="Lambeth",
            label="Select local authority",
        )
    return (local_athority_slider,)


@app.cell
def _(get_la_schools, info_about_schools, local_athority_slider):
    LOCAL_AUTHORITY = local_athority_slider.value

    if info_about_schools is None:
        info_about_schools_la = None
    else:
        info_about_schools_la = get_la_schools(
            info_about_schools,
            LOCAL_AUTHORITY
        )
    return (info_about_schools_la,)


@app.cell
def _(info_about_schools_la, pd):
    from pyproj import Transformer

    def add_lat_lon(df):
        transformer = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)

        # ensure numeric (defensive, in case upstream changes)
        df["Easting"] = pd.to_numeric(df["Easting"], errors="coerce")
        df["Northing"] = pd.to_numeric(df["Northing"], errors="coerce")

        # drop bad rows before transform
        df = df.dropna(subset=["Easting", "Northing"]).copy()

        lons, lats = transformer.transform(
            df["Easting"].values,
            df["Northing"].values
        )

        df["longitude"] = lons
        df["latitude"] = lats

        return df


    if info_about_schools_la is None:
        info_about_schools_la_latlon = None    
    else:
        info_about_schools_la_latlon = add_lat_lon(info_about_schools_la)
    return (info_about_schools_la_latlon,)


@app.cell
def _():
    return


@app.cell
def _(clean_name, info_about_schools_la_latlon):
    # clean EstablishmentName
    if info_about_schools_la_latlon is not None:

        info_about_schools_la_latlon["EstablishmentName_clean"] = (
            info_about_schools_la_latlon["EstablishmentName"].apply(clean_name)
        )
    return


@app.cell
def _(mo):
    upload = mo.ui.file(
        label="Upload Excel or CSV",
        multiple=False,
        filetypes=[".xlsx", ".xls", ".csv"],
    )
    return (upload,)


@app.cell
def _(io, pd, upload):
    uploaded_df = None

    if upload.value:
        file_obj_ = upload.value[0]
        uploaded_name = getattr(file_obj_, "name", "uploaded_file")
        raw_bytes_ = file_obj_.contents

        if raw_bytes_:
            if uploaded_name.lower().endswith(".csv"):
                uploaded_df = pd.read_csv(io.BytesIO(raw_bytes_))
            else:
                uploaded_df = pd.read_excel(io.BytesIO(raw_bytes_))
    return (uploaded_df,)


@app.cell
def _(clean_name, uploaded_df):
    # Hard coded correction of Lambeth school names

    if uploaded_df is not None:
        uploaded_df.loc[uploaded_df["School"] == "Hillmead","School"] = "Hill Mead"

        uploaded_df.loc[uploaded_df["School"] == "Elmwood","School"] = "Elm Wood"

        # clean school name
        uploaded_df["School_clean"] = uploaded_df["School"].apply(clean_name)
    return


@app.cell
def _(clean_name):
    def match_school(name, candidates):
        name_clean = clean_name(name)

        for candidate in candidates:
            candidate_clean = clean_name(candidate)

            if name_clean in candidate_clean or candidate_clean in name_clean:
                return candidate

        return None

    return (match_school,)


@app.cell
def _(
    best_match_school,
    info_about_schools_la_latlon,
    match_school,
    uploaded_df,
):
    if info_about_schools_la_latlon is not None and uploaded_df is not None:

        candidate_names = info_about_schools_la_latlon["EstablishmentName"].tolist()

        # name matching process 1
        uploaded_df["matched_name1"] = uploaded_df["School_clean"].apply(
            lambda x: match_school(x, candidate_names)
        )

        # name matching approach 2
        matches = uploaded_df["School_clean"].apply(
            lambda x: best_match_school(x, candidate_names, min_score=0.35)
        )

        uploaded_df["matched_name2"] = matches.apply(lambda x: x[0])
        uploaded_df["match_score"] = matches.apply(lambda x: x[1])


        # take best match
        uploaded_df["matched_name"] = uploaded_df["matched_name1"].combine_first(
            uploaded_df["matched_name2"]
        )
    return


@app.cell
def _(cluster_df, uploaded_df):
    # combine gov location data onto user loaded school data for display
    uploaded_df_for_display = None


    if uploaded_df is not None and cluster_df is not None:
        uploaded_df_for_display = uploaded_df[['School','Pupils on Roll','matched_name']].merge(cluster_df, left_on='School',right_on='school').drop(axis=0,columns=['number_pupils','school'])
    return (uploaded_df_for_display,)


@app.cell
def _(info_about_schools_la_latlon, uploaded_df):
    # merge gov location data onto user loaded school data
    joined_df = None
    if uploaded_df is not None and info_about_schools_la_latlon is not None:

        joined_df = uploaded_df.merge(
            info_about_schools_la_latlon,
            left_on="matched_name",
            right_on="EstablishmentName",
            how="left"
        )
    return (joined_df,)


@app.cell
def _(joined_df):
    # Check for unmatched schools
    if joined_df is not None:
        unmatched = joined_df[joined_df["matched_name"].isna()]
    #unmatched["School"].head(20)
    return


@app.cell
def _(joined_df):
    # --- prepare dataset for grouping ---
    cluster_df = None

    if joined_df is not None:
        # keep only rows with coordinates and pupil counts
        cluster_df = joined_df.copy()

        # standardise column names for clarity
        cluster_df = cluster_df.rename(columns={
            "School": "school",
            "Pupils on Roll": "number_pupils",
            "latitude": "lat",
            "longitude": "lon"
        })

        # keep only what we need
        cluster_df = cluster_df[
            ["school", "number_pupils", "lat", "lon", "Easting", "Northing"]
        ].reset_index(drop=True)
    return (cluster_df,)


@app.cell
def _(labelled_slider):
    target_number_groups_slider = labelled_slider(
            start=1,
            stop=30,
            step=1,
            value=10,
            label="Number of clusters",
        )

    pupil_weight_slider = labelled_slider(
            start=0,
            stop=5,
            step=0.1,
            value=0.5,
            label="Importance of equal number of pupils",
        )

    school_weight_slider = labelled_slider(
            start=0,
            stop=5,
            step=0.05,
            value=0.5,
            label="Importance of equal number of schools",
        )

    # geography_weight_slider = labelled_slider(
    #         start=0,
    #         stop=5,
    #         step=0.1,
    #         value=0.5,
    #         label="Importance of school closeness",
    #     )

    # max_dist_slider = labelled_slider(
    #         start=1000,
    #         stop=15000,
    #         step=1000,
    #         value=5000,
    #         label="Max distance school may jump",
    #     )
    return (
        pupil_weight_slider,
        school_weight_slider,
        target_number_groups_slider,
    )


@app.cell
def _(pupil_weight_slider, school_weight_slider, target_number_groups_slider):
    TARGET_NUMBER_GROUPS = target_number_groups_slider.value
    PUPIL_WEIGHT = pupil_weight_slider.value
    SCHOOL_WEIGHT = school_weight_slider.value
    # GEOGRAPHY_WEIGHT = geography_weight_slider.value
    # MAX_MOVE_DISTANCE = max_dist_slider.value
    return PUPIL_WEIGHT, SCHOOL_WEIGHT, TARGET_NUMBER_GROUPS


@app.function
def spatially_balanced_partition(
    cluster_df,
    n_groups,
    pupil_col="number_pupils",
    x_col="Easting",
    y_col="Northing",
    lookaround=6,
    pupil_weight=1.0,
    school_weight=0.5,
    compromise_weight=1.0,
    refine=True,
    max_refine_iter=200,
    candidate_groups_n=4,
    max_distance_ratio=1.3,
    max_move_distance=None,
):
    """
    Spatially partitions schools into groups, balancing pupil numbers and school counts.

    Parameters
    ----------
    cluster_df : pandas.DataFrame
        Input dataframe containing schools.
    n_groups : int
        Number of output groups.
    pupil_col : str
        Column containing pupil counts.
    x_col, y_col : str
        Coordinate columns.
    lookaround : int
        Search window around the ideal split points.
    pupil_weight : float
        Importance of balancing pupil numbers.
    school_weight : float
        Importance of balancing school counts.
    compromise_weight : float
        Extra pressure for avoiding solutions where one balance metric is poor.
        Only active when both pupil_weight and school_weight are greater than zero.
    refine : bool
        Whether to run post-processing reassignment.
    max_refine_iter : int
        Maximum refinement iterations.
    candidate_groups_n : int
        Number of nearby groups considered during refinement.
    max_distance_ratio : float
        Geographic guard for reassignment.
        1.0 = only move if new group centre is closer.
        1.3 = good default.
        2.0 = looser.
    max_move_distance : float or None
        Optional hard maximum distance to a new group centre.
        If Easting/Northing are in metres, this is also in metres.
    """

    df = cluster_df.reset_index(drop=True).copy()
    df["_orig_index"] = df.index

    def combined_score(pupil_penalty, school_penalty):
        base_score = (
            pupil_weight * pupil_penalty
            + school_weight * school_penalty
        )

        if pupil_weight <= 0 or school_weight <= 0:
            return base_score

        active_weight = (pupil_weight + school_weight) / 2

        balance_ratio = (
            min(pupil_weight, school_weight)
            / max(pupil_weight, school_weight, 1e-9)
        )

        compromise_strength = (
            compromise_weight
            * active_weight
            * balance_ratio
        )

        compromise_penalty = compromise_strength * max(
            pupil_penalty,
            school_penalty,
        )

        return base_score + compromise_penalty

    def best_split_index(
        sub,
        axis_col,
        target_left_pupils,
        target_left_schools,
        lookaround=6,
    ):
        sub = sub.sort_values(axis_col).reset_index(drop=True)

        cum_pupils = sub[pupil_col].cumsum()

        ideal_pupil_idx = int((cum_pupils - target_left_pupils).abs().idxmin())
        ideal_school_idx = int(round(target_left_schools))

        lo = max(1, min(ideal_pupil_idx, ideal_school_idx) - lookaround)
        hi = min(
            len(sub) - 1,
            max(ideal_pupil_idx, ideal_school_idx) + lookaround + 1,
        )

        candidate_idxs = range(lo, hi)

        best_idx = None
        best_score = None

        total_pupils = sub[pupil_col].sum()
        total_schools = len(sub)

        target_right_pupils = total_pupils - target_left_pupils
        target_right_schools = total_schools - target_left_schools

        axis_range = sub[axis_col].max() - sub[axis_col].min()
        axis_range = max(axis_range, 1)

        for cut in candidate_idxs:
            left = sub.iloc[:cut]
            right = sub.iloc[cut:]

            if len(left) == 0 or len(right) == 0:
                continue

            left_pupils = left[pupil_col].sum()
            right_pupils = right[pupil_col].sum()

            left_schools = len(left)
            right_schools = len(right)

            pupil_penalty = (
                abs(left_pupils - target_left_pupils)
                / max(target_left_pupils, 1)
                + abs(right_pupils - target_right_pupils)
                / max(target_right_pupils, 1)
            ) / 2

            school_penalty = (
                abs(left_schools - target_left_schools)
                / max(target_left_schools, 1)
                + abs(right_schools - target_right_schools)
                / max(target_right_schools, 1)
            ) / 2

            gap = abs(sub.iloc[cut][axis_col] - sub.iloc[cut - 1][axis_col])
            gap_reward = gap / axis_range

            score = combined_score(
                pupil_penalty=pupil_penalty,
                school_penalty=school_penalty,
            )

            # Small geography-preserving reward for clean split gaps.
            score -= 0.05 * gap_reward

            if best_score is None or score < best_score:
                best_score = score
                best_idx = cut

        return sub, best_idx

    def recurse(sub, groups_needed):
        if groups_needed == 1 or len(sub) <= 1:
            return [sub["_orig_index"].tolist()]

        groups_left = groups_needed // 2
        groups_right = groups_needed - groups_left

        total_pupils = sub[pupil_col].sum()

        target_left_pupils = total_pupils * (groups_left / groups_needed)
        target_left_schools = len(sub) * (groups_left / groups_needed)

        x_range = sub[x_col].max() - sub[x_col].min()
        y_range = sub[y_col].max() - sub[y_col].min()

        axis_col = x_col if x_range >= y_range else y_col

        dynamic_lookaround = max(lookaround, len(sub) // 20)

        ordered, cut = best_split_index(
            sub,
            axis_col=axis_col,
            target_left_pupils=target_left_pupils,
            target_left_schools=target_left_schools,
            lookaround=dynamic_lookaround,
        )

        left = ordered.iloc[:cut].copy()
        right = ordered.iloc[cut:].copy()

        return recurse(left, groups_left) + recurse(right, groups_right)

    def balance_components(out):
        group_stats = out.groupby("group_id").agg(
            pupils=(pupil_col, "sum"),
            schools=(pupil_col, "size"),
        )

        target_pupils = out[pupil_col].sum() / n_groups
        target_schools = len(out) / n_groups

        pupil_deviation_penalty = (
            ((group_stats["pupils"] - target_pupils) / max(target_pupils, 1)) ** 2
        ).mean()

        school_deviation_penalty = (
            ((group_stats["schools"] - target_schools) / max(target_schools, 1)) ** 2
        ).mean()

        pupil_range_penalty = (
            group_stats["pupils"].max() - group_stats["pupils"].min()
        ) / max(target_pupils, 1)

        school_range_penalty = (
            group_stats["schools"].max() - group_stats["schools"].min()
        ) / max(target_schools, 1)

        pupil_penalty = (
            pupil_deviation_penalty
            + 0.25 * pupil_range_penalty
        )

        school_penalty = (
            school_deviation_penalty
            + 0.25 * school_range_penalty
        )

        return pupil_penalty, school_penalty

    def balance_score(out):
        pupil_penalty, school_penalty = balance_components(out)

        return combined_score(
            pupil_penalty=pupil_penalty,
            school_penalty=school_penalty,
        )

    def refine_groups(out):
        out = out.copy()
        current_score = balance_score(out)

        distance_floor = 1e-9

        for _ in range(max_refine_iter):
            best_move = None
            best_score = current_score

            stats = out.groupby("group_id").agg(
                pupils=(pupil_col, "sum"),
                schools=(pupil_col, "size"),
                x=(x_col, "mean"),
                y=(y_col, "mean"),
            )

            target_pupils = out[pupil_col].sum() / n_groups
            target_schools = len(out) / n_groups

            for idx, row in out.iterrows():
                current_group = row["group_id"]

                if stats.loc[current_group, "schools"] <= 1:
                    continue

                current_school_excess = (
                    stats.loc[current_group, "schools"] - target_schools
                )

                current_pupil_excess = (
                    stats.loc[current_group, "pupils"] - target_pupils
                )

                # Mostly move out of groups overloaded on at least one metric.
                if current_school_excess <= 0 and current_pupil_excess <= 0:
                    continue

                current_distance = (
                    (stats.loc[current_group, "x"] - row[x_col]) ** 2
                    + (stats.loc[current_group, "y"] - row[y_col]) ** 2
                )

                candidate_distances = []

                for other_group in stats.index:
                    if other_group == current_group:
                        continue

                    new_distance = (
                        (stats.loc[other_group, "x"] - row[x_col]) ** 2
                        + (stats.loc[other_group, "y"] - row[y_col]) ** 2
                    )

                    candidate_distances.append((other_group, new_distance))

                if not candidate_distances:
                    continue

                candidate_distances = sorted(
                    candidate_distances,
                    key=lambda x: x[1],
                )

                candidate_groups = candidate_distances[:candidate_groups_n]

                for new_group, new_distance in candidate_groups:
                    # Geographic jump guard.
                    # Prevent moves to groups whose centre is much further away.
                    if new_distance > max(current_distance, distance_floor) * max_distance_ratio:
                        continue

                    # Optional hard-distance guard.
                    if max_move_distance is not None:
                        if new_distance ** 0.5 > max_move_distance:
                            continue

                    new_school_excess = (
                        stats.loc[new_group, "schools"] - target_schools
                    )

                    new_pupil_excess = (
                        stats.loc[new_group, "pupils"] - target_pupils
                    )

                    # Avoid moving into a group already above target on both metrics.
                    if new_school_excess > 0 and new_pupil_excess > 0:
                        continue

                    trial = out.copy()
                    trial.loc[idx, "group_id"] = new_group

                    trial_score = balance_score(trial)

                    if trial_score < best_score:
                        best_score = trial_score
                        best_move = (idx, new_group)

            if best_move is None:
                break

            idx, new_group = best_move
            out.loc[idx, "group_id"] = new_group
            current_score = best_score

        return out

    partitions = recurse(df, n_groups)

    out = df.copy()
    out["group_id"] = -1

    for group_id, members in enumerate(partitions):
        out.loc[out["_orig_index"].isin(members), "group_id"] = group_id

    if refine:
        out = refine_groups(out)

    out = out.drop(columns=["_orig_index"])

    return out


@app.cell
def _(PUPIL_WEIGHT, SCHOOL_WEIGHT, TARGET_NUMBER_GROUPS, cluster_df):
    # Perform partitioning
    cluster_df_partitioned = None

    if cluster_df is not None:

        cluster_df_partitioned = spatially_balanced_partition(
            cluster_df,
            n_groups=TARGET_NUMBER_GROUPS,
            pupil_col="number_pupils",
            x_col="Easting",
            y_col="Northing",
            pupil_weight=PUPIL_WEIGHT,
            school_weight=SCHOOL_WEIGHT,
        )
    return (cluster_df_partitioned,)


@app.cell
def _(TARGET_NUMBER_GROUPS, cluster_df_partitioned, mo):

    group_summary = None
    group_summary_for_display = None

    if cluster_df_partitioned is not None:
        group_summary = (
            cluster_df_partitioned.groupby("group_id", as_index=False)
            .agg(
                schools=("school", "count"),
                pupils=("number_pupils", "sum"),
                mean_lat=("lat", "mean"),
                mean_lon=("lon", "mean"),
            )
        )

        target = cluster_df_partitioned["number_pupils"].sum() / TARGET_NUMBER_GROUPS
        group_summary["pct_from_target"] = (
            (group_summary["pupils"] - target) / target * 100
        ).round(1)

        #group_summary_for_display = group_summary.sort_values("pupils")
        group_summary_for_display = mo.ui.table(group_summary.sort_values("pupils")[['group_id','schools','pupils','pct_from_target']].sort_values(by='group_id').reset_index(drop=True))
    return group_summary, group_summary_for_display


@app.function
def plot_group_balance(group_summary):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    if group_summary is None or len(group_summary) == 0:
        return None

    df = group_summary.sort_values("pupils").reset_index(drop=True)

    pupils_mean = df["pupils"].mean()
    schools_mean = df["schools"].mean()

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Pupils per group", "        Schools per group"),
        shared_yaxes=True
    )

    fig.layout.annotations[0].update(x=0.0, xanchor="left")
    fig.layout.annotations[1].update(x=0.5, xanchor="left")

    # pupils chart
    fig.add_trace(
        go.Bar(
            x=df["pupils"],
            y=df["group_id"].astype(str),
            orientation="h",
            marker_color="#4C78A8",
            customdata=df[["schools", "pct_from_target"]],
            hovertemplate=(
                "Group %{y}<br>"
                "Pupils: %{x}<br>"
                "Schools: %{customdata[0]}<br>"
                "Pct from target: %{customdata[1]:.1f}%<extra></extra>"
            )
        ),
        row=1,
        col=1
    )

    # schools chart

    fig.add_trace(
        go.Bar(
            x=df["schools"],
            y=df["group_id"].astype(str),
            orientation="h",
            marker_color="#F28E2B",
            customdata=df[["pupils"]],
            hovertemplate=(
                "Group %{y}<br>"
                "Schools: %{x}<br>"
                "Pupils: %{customdata[0]}<extra></extra>"
            )
        ),
        row=1,
        col=2
    )


    # mean lines
    fig.add_vline(x=pupils_mean, line_dash="dash", line_color="red", row=1, col=1)
    fig.add_vline(x=schools_mean, line_dash="dash", line_color="red", row=1, col=2)

    # mean labels
    fig.add_annotation(
        x=pupils_mean,
        y=1.05,
        xref="x1",
        yref="paper",
        text=f"Mean: {pupils_mean:.0f}",
        showarrow=False,
        font=dict(color="red")
    )

    fig.add_annotation(
        x=schools_mean,
        y=1.05,
        xref="x2",
        yref="paper",
        text=f"Mean: {schools_mean:.1f}",
        showarrow=False,
        font=dict(color="red")
    )

    fig.update_layout(
        height=500,
        showlegend=False,
        margin=dict(l=40, r=40, t=80, b=40)
    )

    fig.update_xaxes(title_text="Pupils", row=1, col=1)
    fig.update_xaxes(title_text="Schools", row=1, col=2)
    fig.update_yaxes(title_text="Group", row=1, col=1)

    return fig


@app.cell
def _(group_summary):
    if group_summary is None or len(group_summary) == 0:
        cluster_number_chart = None
    else:
        cluster_number_chart = plot_group_balance(group_summary)
    return (cluster_number_chart,)


@app.cell
def _(cluster_df_partitioned):
    # table for display
    cluster_results_for_display = None

    if cluster_df_partitioned is not None:
        cluster_results_for_display = cluster_df_partitioned[['school','number_pupils','group_id','lat','lon']]
    return (cluster_results_for_display,)


@app.cell
def _(PUPIL_WEIGHT, SCHOOL_WEIGHT, TARGET_NUMBER_GROUPS, cluster_df, mo):

    if cluster_df is None or len(cluster_df) == 0:
        summary_text = mo.md("Load data to view clustering summary.")
    else:
        total_schools = len(cluster_df)
        total_pupils = int(cluster_df["number_pupils"].sum())

        target_pupils_per_group = int(total_pupils / TARGET_NUMBER_GROUPS)

        summary_text_stats = mo.md(f"""

            - **Total schools:** {total_schools}
            - **Total pupils:** {total_pupils}
            - **Target number of groups:** {TARGET_NUMBER_GROUPS}
            - **Target pupils per group:** {target_pupils_per_group}""")

        summary_text_setting = mo.md(f"""

            - **Pupil balance weight:** {PUPIL_WEIGHT:.2f}  
            - **School balance weight:** {SCHOOL_WEIGHT:.2f}
                """)
        summary_text = mo.hstack([summary_text_stats,summary_text_setting])
    return (summary_text,)


@app.cell
def _(go, group_summary):

    def plot_scores(group_summary):

        effort_scores = (group_summary['schools']/group_summary['schools'].max())*(group_summary['pupils']/group_summary['pupils'].max())*100


        fig = go.Figure(
            go.Bar(
                x=effort_scores.index,
                y=effort_scores.values,
                hovertemplate='Group: %{x}<br>Score: %{y:.1f}<extra></extra>'
            )
        )

        fig.update_layout(
            title="Score = [% max pupils] x [% max schools]",
            xaxis_title="Group",
            yaxis_title="Score"
        )

        fig.update_layout(
            width=1000,
            height=400
        )

        fig.update_xaxes(
            tickmode='array',
            tickvals=effort_scores.index,
            ticktext=effort_scores.index,
        )

        return fig

    scores_chart = None
    if group_summary is not None:
        scores_chart = plot_scores(group_summary)
    return (scores_chart,)


@app.cell
def _(cluster_df, group_summary, mo):
    if cluster_df is None or len(cluster_df) == 0:
        group_stats = mo.md("")
    else:
        min_schools = group_summary['schools'].min()
        max_schools = group_summary['schools'].max()
        diff_schools = max_schools - min_schools
        mean_schools = group_summary['schools'].mean()

        min_pupils = group_summary['pupils'].min()
        max_pupils = group_summary['pupils'].max()
        diff_pupils = max_pupils - min_pupils
        mean_pupils = group_summary['pupils'].mean()



        group_stats_schools = mo.md(f"""

            - **Min schools:** {min_schools}
            - **Max schools:** {max_schools}
            - **Max - min schools:** {diff_schools}
            - **Mean schools:** {mean_schools:.1f}
            """)

        group_stats_pupils = mo.md(f"""

            - **Min pupils:** {min_pupils}
            - **Max pupils:** {max_pupils}
            - **Max - min pupils:** {diff_pupils}
            - **Mean pupils:** {mean_pupils:.1f}
                """)

        group_stats = mo.hstack([group_stats_pupils,group_stats_schools])
    return (group_stats,)


@app.cell
def _(cluster_df_partitioned, colors, folium, plt):
    def plot_groups_map(df):
        # centre map
        m = folium.Map(
            location=[df["lat"].mean(), df["lon"].mean()],
            zoom_start=12,
            tiles="cartodbpositron"
        )

        # colour scale (based on group ids)
        n_groups = df["group_id"].nunique()
        cmap = plt.get_cmap("tab10", n_groups)

        def get_colour(group_id):
            rgba = cmap(group_id)
            return colors.to_hex(rgba)

        # plot each school
        for _, row in df.iterrows():
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=4 + (row["number_pupils"] ** 0.5) * 0.2,
                color=get_colour(int(row["group_id"])),
                fill=True,
                fill_opacity=0.8,
                popup=(
                    f"{row['school']}<br>"
                    f"Pupils: {int(row['number_pupils'])}<br>"
                    f"Group: {int(row['group_id'])}"
                ),
            ).add_to(m)



        group_centres = (
            cluster_df_partitioned.groupby("group_id")
            .agg(lat=("lat", "mean"), lon=("lon", "mean"))
        )

        for gid, row in group_centres.iterrows():
            folium.Marker(
                location=[row["lat"], row["lon"]],
                icon=folium.DivIcon(html=f"<b>{gid}</b>")
            ).add_to(m)


        return m

    return (plot_groups_map,)


@app.cell
def _(cluster_df_partitioned, plot_groups_map):
    # generate plot
    map = None
    if cluster_df_partitioned is not None: 
        map = plot_groups_map(cluster_df_partitioned)
    return (map,)


@app.cell
def _(mo):
    def labelled_slider(
        label,
        start,
        stop,
        value,
        *,
        decimals=0,
        step=None,
    ):
        fmt = f"{{:.{decimals}f}}"
        range_str = f"<span style='font-weight:normal'>({fmt.format(start)}–{fmt.format(stop)})</span>"
        if "|" in label:
            title, note = label.split("|", 1)
            formatted_label = f"{title.strip()} {range_str}<br><span style='font-weight:normal;font-size:0.85em'>{note.strip()}</span>"
        else:
            formatted_label = f"{label} {range_str}"
        slider_kwargs = {
            "label": formatted_label,
            "value": value,
            "show_value": True,
        }
        if step is not None:
            slider_kwargs["step"] = step

        return mo.ui.slider(start, stop, **slider_kwargs)

    return (labelled_slider,)


@app.cell
def _(np, pd):
    def compute_balance_metrics(clustered_df):
        summary = (
            clustered_df.groupby("group_id")
            .agg(
                pupils=("number_pupils", "sum"),
                schools=("number_pupils", "size"),
            )
        )

        pupil_range = summary["pupils"].max() - summary["pupils"].min()
        school_range = summary["schools"].max() - summary["schools"].min()

        return pupil_range, school_range


    def optimise_weights_full(cluster_df, n_groups):
        results = []

        weight_values = np.arange(0, 2.1, 0.1)

        for pw in weight_values:
            for sw in weight_values:
                if pw == 0 and sw == 0:
                    continue

                clustered = spatially_balanced_partition(
                    cluster_df,
                    n_groups=n_groups,
                    pupil_weight=pw,
                    school_weight=sw,
                )

                pupil_range, school_range = compute_balance_metrics(clustered)

                score = (
                    1 * pupil_range
                    + 500 * school_range
                )

                results.append({
                    "pupil_weight": pw,
                    "school_weight": sw,
                    "pupil_range": pupil_range,
                    "school_range": school_range,
                    "score": score
                })

        return pd.DataFrame(results)

    return (optimise_weights_full,)


@app.cell
def _(go):
    def plot_weight_search(results_df):
        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=results_df["pupil_range"],
                y=results_df["school_range"],
                mode="markers",
                marker=dict(
                    size=10,
                    color=results_df["score"],
                    colorscale="Viridis",
                    showscale=True,
                    colorbar=dict(title="Score"),
                ),
                text=(
                    "pw=" + results_df["pupil_weight"].astype(str)
                    + ", sw=" + results_df["school_weight"].astype(str)
                ),
                hovertemplate=(
                    "Pupil range: %{x}<br>"
                    "School range: %{y}<br>"
                    "%{text}<br>"
                    "Score: %{marker.color}<extra></extra>"
                ),
            )
        )

        fig.update_layout(
            title="Weight search: pupil vs school balance",
            xaxis_title="Pupil range (max - min)",
            yaxis_title="School range (max - min)",
            width=800,
            height=500
        )

        return fig

    return (plot_weight_search,)


@app.cell
def _(mo):
    run_optimisation_button = mo.ui.run_button(label="🎲 Suggest params")
    return (run_optimisation_button,)


@app.cell
def _(plot_weight_search, results_df):
    optimisation_chart = None

    if results_df is not None:
        optimisation_chart = plot_weight_search(results_df)
    return (optimisation_chart,)


@app.cell
def _(
    TARGET_NUMBER_GROUPS,
    cluster_df,
    mo,
    optimise_weights_full,
    run_optimisation_button,
):
    results_df = None
    best = None
    best_text = None

    if cluster_df is not None and run_optimisation_button.value:

        results_df = optimise_weights_full(cluster_df, TARGET_NUMBER_GROUPS)

        best = results_df.loc[results_df["score"].idxmin()]

        best_text = mo.md(
        f"Suggestion: Pupil weight={best['pupil_weight']:.2f},   school weight={best['school_weight']:.2f}  → pupil range={int(best['pupil_range'])}, school range={int(best['school_range'])}"
    )
    return best_text, results_df


if __name__ == "__main__":
    app.run()
