#--------------------             
# Author : Serge Zaugg
# Description : define big UI elements plot rendering code here 
#--------------------

import streamlit as st
from streamlit import session_state as ss
import plotly.express as px
import altair as alt
import pandas as pd 


# Define static colors used by all plots 
colrs = ["#eeeeee", "#23a7e4", "#f5630f"]
colrs_grid = ["#535053", "#18D43D",]


# ---------------------------
# ui elements  

def ui_render_basic_facet_plot_page(data, key, plotfun):
    """
    """
    with st.sidebar:
        # select via form
        with st.form(key="disease_form0"):    
            radio_labels = {"incValue" : "Incidence", "value" : "Count", }
            selected_outcome = st.radio("Select outcome", options = radio_labels.keys(), index=0, key = key + "sel_outcome_", 
                persist_state = "session", horizontal=True, 
                format_func=lambda x: radio_labels[x],
                )
    
            opt_disea = data['dis_abbrev'].unique().tolist()
            sel_dis = st.multiselect("Select diseases", options=opt_disea, default=opt_disea[0:6], key = key + "disease_form1")
            submitted = st.form_submit_button("Render plots", key = key + "disease_form2")

    # apply user selection upon user's confirmation
    n_dis = len(sel_dis)
    df_plot = data[data['dis_abbrev'].isin(sel_dis)]

    fig_a = plotfun(x = df_plot, xvar = "date",  n_facets = n_dis, outcome = selected_outcome, 
        labels = ss.labels, show_x_grid = False, facet_labels = True)
    
    with st.container(border=True):
        st.plotly_chart(fig_a, use_container_width=True, key = "k_fig_a")
    st.text("Tip: Select one or more diseases using the left sidebar.")  

          
def ui_render_ma_resid_page(dat_wide, key, left_title, seasonality):
    """
    """
    with st.sidebar:
        # select outcome and diseases via form
        with st.form(key="sel_outcome_0"):
            selected_outcome = st.radio("Select outcome", options = ["Incidence", "Count"], index=0, key = key + "sel_outcome_1", 
                persist_state = "session", horizontal=True,)
    
            opt_disea = dat_wide['dis_abbrev'].unique().tolist()
            sel_dis = st.multiselect("Select diseases", options=opt_disea, default=opt_disea[0:2], 
                max_selections=10, key = key + "disease_form1")
            submitted = st.form_submit_button("Render plots", key = key + "disease_form2")

    # temp 
    if selected_outcome == "Incidence": 
        yvars = ["incValue", "incValue_ma", "incValue_residuals"]     
    if selected_outcome == "Count":
        yvars = ["value", "value_ma", "value_residuals"]

    n_dis = len(sel_dis)
    df_plot_wide = dat_wide[dat_wide['dis_abbrev'].isin(sel_dis)]

    # make plot with trend and data  
    fig_smo = make_plot_smo(df_plot = df_plot_wide, y_var1 = yvars[0], y_var2 = yvars[1], labels = ss.labels, n_facets = n_dis)

    # make plot with residuals
    # fig_res = make_plot_resid(df_wide = df_plot_wide, xvar = "date", outcome = yvars[2], labels = ss.labels, n_facets = n_dis)
    fig_res = make_plot_resid(df_wide = df_plot_wide, xvar = "date", outcome = yvars[2], labels = ss.labels, n_facets = n_dis)




    # seasonality plot 
    fig_seas = make_lineplot_all_by_disease(x = df_plot_wide, xvar = seasonality, col_var = "year", 
        n_facets = n_dis, outcome = yvars[0], 
        labels = ss.labels, show_x_grid = False,
        facet_labels = True)



    with st.container(border=True):

        st.markdown(left_title, unsafe_allow_html=True)
        
        c0, c1 = st.columns([8,8])
        with c0:
            tab1, tab2, tab3 = st.tabs(["Values", "", ""], width="stretch", default="Values")
            with tab1:
                # st.plotly_chart(fig_smo, use_container_width=True, key = "two_steps_smo")
                # new 
                st.altair_chart(fig_smo, theme="streamlit", width="stretch")

        with c1:   
            tab1, tab2, tab3 = st.tabs(["", "Seasonality", "Residuals"], width="stretch", default="Seasonality")
            with tab2:
                # st.plotly_chart(fig_seas, use_container_width=True, key = "two_steps_seasonality_2")
                st.altair_chart(fig_seas, theme="streamlit", width="stretch")

            with tab3:
                # st.plotly_chart(fig_res, use_container_width=True, key = "two_steps_residuals_2")
                st.altair_chart(fig_res, theme="streamlit",  width="stretch")
           
    st.text("Tip: Select one or more diseases using the left sidebar.")


def ui_render_landing_page(df_trend, df_age, key, height, width, col_tit, use_contw, facet_col_spacing, y_var1, y_var2):
    """ 
    render the landing page 
    """

    fig_bar  = make_data_age_barplot(df_age, height)
    fig_grid = make_mini_trend_plot_grid(df_trend, height, width, facet_col_spacing, y_var1, y_var2)

    c0, c1 = st.columns([2,9], border =True)
    with c0:
        st.text(col_tit[0])
        st.plotly_chart(fig_bar, use_container_width=False, key = "landing_barplot_" + key, 
            config={
                "displayModeBar": False,  # Hide toolbar
                "scrollZoom": False,      # Disable scroll zoom
            },
        )
    with c1:
        st.text(col_tit[1])
        st.plotly_chart(fig_grid, use_container_width=use_contw, key = "landing_gridplot_" + key, 
            config={
                "displayModeBar": False,  # Hide toolbar
                "scrollZoom": False,      # Disable scroll zoom
            },
        )


# ---------------------------
# plots


# @st.cache_data(show_spinner="Creating plots")
# def make_lineplot_all_by_disease(x, xvar, col_var, n_facets, outcome, labels, facet_labels, show_x_grid):

#     # pre-compute vertical spacings dependent on n_facets
#     facet_height = 150
#     spacing_px = 60
#     height_b = (n_facets * facet_height + (n_facets - 1) * spacing_px + 200)
#     facet_row_spacing = spacing_px / height_b

#     # sort before plotting
#     x = x.sort_values(["disease", col_var, xvar])

#     fig = px.line(
#         data_frame = x,
#         x = xvar,
#         y = outcome,
#         color = col_var,
#         facet_row= "disease",
#         facet_row_spacing = facet_row_spacing,
#         markers=True,
#         height = height_b,
#         labels=labels,
#         )

#     fig.update_traces(marker=dict(size=5))   
#     fig.update_layout(
#         showlegend=False,
#         margin=dict(l=30, r=80, t=50, b=40),
#         legend=dict(title=None, bordercolor="white", borderwidth=1, orientation="h", x=0, xanchor="left", y=1.015, yanchor="top",),
#         )
#     fig.update_xaxes(
#         showline = True, linewidth=1.8, mirror=True, showticklabels=True, ticks="inside",
#         title_font=dict(size=14),
#         # dtick="M12", 
#         tick0="2000-01-01", 
#         gridcolor=colrs_grid[0],
#         showgrid=show_x_grid, 
#         )   
#     fig.update_yaxes(
#         showgrid=True, 
#         gridcolor=colrs_grid[0],
#         matches=None,
#         showline = True, linewidth=1.8, mirror=True,
#         title_font=dict(size=16),
#         range=[0.0, None]
#         ) 

#     fig.for_each_annotation(lambda a: a.update(x=1.015,font=dict(size=16)))
#     for annotation in fig.layout.annotations:
#         annotation.text = annotation.text.replace("disease=", "")
#         annotation.textangle = -90
#     if facet_labels == False:
#         fig.for_each_annotation(lambda a: a.update(text=""))    

#     return fig



@st.cache_data(show_spinner="Creating plots")
def make_lineplot_all_by_disease(x, xvar, col_var, n_facets, outcome,labels, facet_labels, show_x_grid):
    """
    Faceted time-series plots using Altair.
    One row per disease, coloured by col_var.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    x = x.sort_values(
        ["disease", col_var, xvar]
    ).copy()

    # -----------------------------------------
    # Axis titles
    # -----------------------------------------

    x_title = labels.get(xvar, xvar)
    y_title = labels.get(outcome, outcome)
    color_title = labels.get(col_var, col_var)

    # -----------------------------------------
    # Line plot with markers
    # -----------------------------------------

    chart = (
        alt.Chart(x)
        .mark_line(
            point=alt.OverlayMarkDef(
                filled=True,
                size=25
            ),
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                f"{xvar}:T",
                title=x_title,
                axis=alt.Axis(
                    grid=show_x_grid,
                    gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=y_title,
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(
                    grid=True,
                    gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    titleFontSize=14
                )
            ),

            color=alt.Color(
                f"{col_var}:N",
                title=color_title
            ),

            detail=alt.Detail(
                "disease:N"
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip(f"{xvar}:T", title=x_title),
                alt.Tooltip(f"{col_var}:N", title=color_title),
                alt.Tooltip(f"{outcome}:Q", title=y_title, format=".2f")
            ]
        )
        .properties(
            height=150
        )
    )

    # -----------------------------------------
    # Faceting
    # -----------------------------------------

    chart = (
        chart
        .facet(
            row=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labels=facet_labels,
                    labelFontSize=16,
                    labelFontWeight="bold",
                    labelAngle=-90,
                    labelPadding=12,
                    orient="right"
                )
            )
        )
        .resolve_scale(
            x="shared",
            y="independent",
            color="shared"
        )
        .configure_facet(
            spacing=60
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=1
        )
    )

    return chart




@st.cache_data(show_spinner="Creating plots")
def make_barplot_by_disease_dense_wrapped(x, xvar, n_facets, outcome, labels, facet_labels, show_x_grid):
    """
    """
    # pre-compute vertical spacings dependent on n_facets
    facet_height = 90
    spacing_px = 70
    height_b = ((n_facets/3) * facet_height + ((n_facets/3) - 1) * spacing_px + 200)
    facet_row_spacing = 1.2*(spacing_px / height_b)

    fig = px.bar(
        data_frame = x,
        x = xvar,
        y = outcome,
        facet_col= "disease",
        facet_col_wrap=3,
        facet_row_spacing = facet_row_spacing,
        facet_col_spacing = 0.05,
        height = height_b,
        labels=labels,
        color_discrete_sequence=[colrs[1]]
        )
    fig.update_layout(
        showlegend=False,
        margin=dict(l=30, r=35, t=50, b=40),
        legend=dict(title=None, bordercolor="white", borderwidth=1, orientation="h", x=0, xanchor="left", y=1.015, yanchor="top",),
        )
    fig.update_xaxes(
        showline = True, linewidth=1.8, mirror=True, showticklabels=True, ticks="inside",
        title_font=dict(size=14),
        dtick="M12", tick0="2000-01-01", gridcolor=colrs_grid[0],
        showgrid=show_x_grid, 
        )   
    fig.update_yaxes(
        showgrid=True, 
        gridcolor=colrs_grid[0],
        matches=None,
        showline = True, linewidth=1.8, mirror=True,
        title_font=dict(size=16),
        range=[0.0, None],
        showticklabels=True,
        ticks="inside"
        ) 
    for annotation in fig.layout.annotations:
        annotation.text = annotation.text.replace("disease=", "")
        annotation.yshift = 10  
    if facet_labels == False:
        fig.for_each_annotation(lambda a: a.update(text="")) 
    return fig


# @st.cache_data(show_spinner="Creating plots")
# def make_plot_resid(df_wide, xvar, outcome, labels, n_facets):
#     """  
#     """
#     # pre-compute vertical spacings dependent on n_facets
#     facet_height = 150
#     spacing_px = 60
#     height_b = (n_facets * facet_height + (n_facets - 1) * spacing_px + 200)
#     facet_row_spacing = spacing_px / height_b
 

#     fig_res = px.line(
#         data_frame = df_wide,
#         x = xvar,
#         y = outcome,
#         facet_row= "disease",
#         facet_row_spacing = facet_row_spacing,
#         height = height_b,
#         labels=labels,
#         color_discrete_sequence=[colrs[1]],
#         )
#     # add margin left and right 
#     x_min = df_wide["date"].min()
#     x_max = df_wide["date"].max()
#     margin = (x_max - x_min) * 0.03
#     fig_res.update_xaxes(range=[x_min - margin, x_max + margin])
    
#     fig_res.add_hline(y=0.0, line_color=colrs[2], line_width=2)
#     fig_res.update_layout(
#         showlegend=False,
#         margin=dict(l=30, r=80, t=50, b=40),
#         )
#     fig_res.update_xaxes(
#         showline = True, linewidth=1.8, mirror=True, showticklabels=True, ticks="inside",
#         title_font=dict(size=14),
#         # dtick="M12", 
#         tick0="2000-01-01", 
#         gridcolor=colrs_grid[0],
#         showgrid=False, 
#         )   
#     fig_res.update_yaxes(
#         showgrid=True, 
#         gridcolor=colrs_grid[0],
#         matches=None,
#         showline = True, linewidth=1.8, mirror=True,
#         title_font=dict(size=16),
#         range=[0.0, None]
#         ) 
#     fig_res.for_each_annotation(lambda a: a.update(x=1.015,font=dict(size=16)))
#     for annotation in fig_res.layout.annotations:
#         annotation.text = annotation.text.replace("disease=", "")
#         annotation.textangle = -90

#     return fig_res    



@st.cache_data(show_spinner="Creating plots")
def make_plot_resid(df_wide, xvar, outcome, labels, n_facets):
    """
    Faceted residual plots using Altair.
    One row per disease, with a horizontal zero reference line.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    df = df_wide[
        ["disease", xvar, outcome]
    ].copy()

    df[xvar] = pd.to_datetime(df[xvar])

    # -----------------------------------------
    # X-axis limits
    # -----------------------------------------

    x_min = df[xvar].min()
    x_max = df[xvar].max()

    margin = (x_max - x_min) * 0.03

    x_domain = [
        x_min - margin,
        x_max + margin
    ]

    # -----------------------------------------
    # Residual time series
    # -----------------------------------------

    line = (
        alt.Chart(df)
        .mark_line(
            color=colrs[1],
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                f"{xvar}:T",
                title=labels.get(xvar, xvar),
                scale=alt.Scale(domain=x_domain),
                axis=alt.Axis(
                    grid=False,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=labels.get(outcome, outcome),
                # scale=alt.Scale(zero=True),
                axis=alt.Axis(
                    grid=True,
                    gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    titleFontSize=14
                )
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip(f"{xvar}:T", title="Date"),
                alt.Tooltip(
                    f"{outcome}:Q",
                    title="Residual",
                    format=".2f"
                )
            ]
        )
        .properties(
            height=150
        )
    )

    # -----------------------------------------
    # Zero reference line
    # -----------------------------------------

    zero_line = (
        alt.Chart(
            pd.DataFrame({"zero": [0]})
        )
        .mark_rule(
            color=colrs[2],
            strokeWidth=2
        )
        .encode(
            y="zero:Q"
        )
    )

    # -----------------------------------------
    # Layer and facet
    # -----------------------------------------

    chart = (
    alt.layer(
        line,
        # zero_line,
        data=df
    )
    .facet(
        row=alt.Facet(
            "disease:N",
            title=None,
            header=alt.Header(
                labelFontSize=16,
                labelFontWeight="bold",
                labelAngle=-90,
                labelPadding=12,
                orient="right"
            )
        )
    )
    .resolve_scale(
        x="shared",
        y="independent"
    )
    .configure_facet(spacing=60)
    .configure_view(
        stroke="#888888",
        strokeWidth=1
    )
   
    )

    return chart



# @st.cache_data(show_spinner="Creating plots")
# def make_plot_smo(df_plot, y_var1, y_var2, labels, n_facets):
#     """  
#     """
#     new_outcome_name = y_var1 + "_long"

#     # keep only vars needed below
#     df_plot = df_plot[["disease", "date", y_var1, y_var2]]

#     # reshape for easy plotting with 'color' argument
#     df_long = df_plot.melt(id_vars=[c for c in df_plot.columns if c not in [y_var1, y_var2]],
#         value_vars=[y_var1, y_var2],
#         var_name = "measure",
#         value_name = new_outcome_name)

#     # pre-compute vertical spacings dependent on n_facets
#     facet_height = 150
#     spacing_px = 60
#     height_b = (n_facets * facet_height + (n_facets - 1) * spacing_px + 200)
#     facet_row_spacing = spacing_px / height_b

#     fig_smo = px.line(
#         data_frame = df_long,
#         x = "date",
#         y = new_outcome_name,
#         color = "measure",
#         facet_row= "disease",
#         facet_row_spacing = facet_row_spacing, # 0.01,
#         height = height_b, # 6500,
#         color_discrete_map={
#             y_var1: colrs[1],
#             y_var2: colrs[2],
#         },
#         labels=labels,
#         )

#     # add margin left and right 
#     x_min = df_long["date"].min()
#     x_max = df_long["date"].max()
#     margin = (x_max - x_min) * 0.03
#     fig_smo.update_xaxes(range=[x_min - margin, x_max + margin])

#     fig_smo.update_layout(
#         showlegend=False,
#         margin=dict(l=30, r=80, t=50, b=40),
#         )
#     fig_smo.update_xaxes(
#         showline = True, linewidth=1.8, mirror=True, showticklabels=True, ticks="inside",
#         title_font=dict(size=14),
#         # dtick="M12", 
#         tick0="2000-01-01", 
#         gridcolor=colrs_grid[0],
#         showgrid=False, 
#         )   
#     fig_smo.update_yaxes(
#         showgrid=True, 
#         gridcolor=colrs_grid[0],
#         matches=None,
#         showline = True, linewidth=1.8, mirror=True,
#         title_font=dict(size=16),
#         range=[0.0, None]
#         ) 
#     fig_smo.for_each_annotation(lambda a: a.update(x=1.015,font=dict(size=16)))
#     for annotation in fig_smo.layout.annotations:
#         annotation.text = annotation.text.replace("disease=", "")
#         annotation.textangle = -90
#     # fig_smo.for_each_annotation(lambda a: a.update(text=""))    
#     return fig_smo    


@st.cache_data(show_spinner="Creating plots")
def make_plot_smo(df_plot, y_var1, y_var2, labels, n_facets):
    """
    Faceted time-series plots using Altair.
    One row per disease, two measures per panel.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    new_outcome_name = y_var1 + "_long"

    df_plot = df_plot[
        ["disease", "date", y_var1, y_var2]
    ].copy()

    df_plot["date"] = pd.to_datetime(df_plot["date"])

    df_long = df_plot.melt(
        id_vars=["disease", "date"],
        value_vars=[y_var1, y_var2],
        var_name="measure",
        value_name=new_outcome_name
    )

    # -----------------------------------------
    # Axis limits
    # -----------------------------------------

    x_min = df_long["date"].min()
    x_max = df_long["date"].max()

    margin = (x_max - x_min) * 0.03

    x_domain = [
        x_min - margin,
        x_max + margin
    ]

    # -----------------------------------------
    # Scatter / line chart
    # -----------------------------------------

    points = (
        alt.Chart(df_long)
        .mark_line(
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                "date:T",
                title=labels.get("date", "Date"),
                scale=alt.Scale(domain=x_domain),
                axis=alt.Axis(
                    grid=False,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{new_outcome_name}:Q",
                title=labels.get(
                    new_outcome_name,
                    labels.get(y_var1, None)
                ),
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(
                    grid=True,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    titleFontSize=14
                )
            ),

            color=alt.Color(
                "measure:N",
                title=None,
                scale=alt.Scale(
                    domain=[y_var1, y_var2],
                    range=[colrs[1], colrs[2]]
                ),
                legend=None
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip("date:T", title="Date"),
                alt.Tooltip("measure:N", title="Measure"),
                alt.Tooltip(
                    f"{new_outcome_name}:Q",
                    title="Value",
                    format=".2f"
                )
            ]
        )
        .properties(
            height=150
        )
    )

    # -----------------------------------------
    # Faceting
    # -----------------------------------------

    chart = (
        points
        .facet(
            row=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labelFontSize=16,
                    labelFontWeight="bold",
                    labelAngle=-90,
                    labelPadding=12,
                    orient="right"
                )
            )
        )
        .resolve_scale(
            x="shared",
            y="independent"
        )
        .configure_facet(
            spacing=60
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=1
        )
    )

    return chart






@st.cache_data(show_spinner="Creating plots")
def make_mini_trend_plot_grid(df_plot, height, width, facet_col_spacing, y_var1, y_var2):
    """ 
    Make trend grid plots for the landing page. 
    df_plot : A data frame in wide format
    The df must also contain "date" (pd.timestamp) for trace plots and "disease" to make facets.
    """

    # keep only vars needed below
    df_plot = df_plot[["disease", "date", y_var1, y_var2]]

    # reshape for easy plotting with 'color' argument
    df_plot = df_plot.melt(id_vars=[c for c in df_plot.columns if c not in [y_var1, y_var2]],
        value_vars=[y_var1, y_var2],
        var_name="measure",
        value_name= "resp_var")

    fig = px.line(
        data_frame = df_plot,
        x = "date",
        y = "resp_var",
        color = "measure",
        facet_col = "disease",
        facet_col_wrap = 6,
        facet_row_spacing = 0.05,
        facet_col_spacing = facet_col_spacing, # 0.10, # 0.04,
        height = height,
        width = width,
        color_discrete_map={
            y_var1: colrs[1],
            y_var2: colrs[2],
            },
        )
    # label the values in legend 
    for trace in fig.data:
        trace.name = {y_var1: "Data", y_var2: "Trend"}.get(trace.name, trace.name)
    fig.update_traces(line=dict(width=3.0))
    fig.update_layout(
        showlegend=True,
        legend_title_text=None,
        margin=dict(l=50, r=50, t=10, b=40),
        legend_font_size=14.4,
        )
    fig.update_xaxes(
        showline = True, linewidth=1.8, mirror=True, 
        title_font=dict(size=14),
        dtick="M6",
        gridcolor=colrs_grid[0],
        showgrid=False,
        title_text=None,
        showticklabels=False, 
        ticks=""
        )   
    fig.update_yaxes(
        matches=None,
        showticklabels=True,
        ticks="inside",
        showline=True,
        gridcolor=colrs_grid[0],
        showgrid=False,
        linewidth=1.8,
        mirror=True,
        title_font=dict(size=16),
        rangemode="tozero",
        title_text=None
    )
    for ann in fig.layout.annotations:
        ann.text = ann.text.replace("disease=", "")
        ann.update(y = ann.y + 0.008, yanchor="top")

    fig.add_vline(x=ss.ref_date,line_color="green",line_width=2,line_dash="dot",)
    return(fig)


@st.cache_data(show_spinner="Creating plots")
def make_data_age_barplot(df_plot, height):
    """
    df_plot : A data frame that has exactly one row per disease
    and at least the columns 'dis_abbrev' and 'days_elapsed'
    """
    df_bar_plot = df_plot.sort_values('dis_abbrev', ascending=False)
    labels = {"days_elapsed" :  "Data age [days]",}
    fig_bar = px.bar(
        data_frame=df_bar_plot,
        x='days_elapsed',
        y='dis_abbrev',
        color='days_elapsed',
        height=height,
        orientation="h",
        labels=labels,
        color_continuous_scale='bluered',
        range_color=[0, 150],  # fixed mapping: 0–365 days
        )   
    fig_bar.update_xaxes(range=[0, 200])
    fig_bar.update_yaxes(showline = True, linewidth=1.8, mirror=True, title_text=None,)
    fig_bar.update_xaxes(showline = True, linewidth=1.8, mirror=True, )
    fig_bar.update_traces(width=0.5)
    fig_bar.update_coloraxes(showscale=False)
    fig_bar.update_layout(margin=dict(l=50, r=10, t=10, b=40))
    return fig_bar

