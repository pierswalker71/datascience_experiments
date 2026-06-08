# School Grouping Decision Support Tool

An interactive decision-support app for helping local authorities create fair, geographically sensible school allocation groups.

## Overview

This project supports a common operational planning problem in local government: how to divide schools into groups that can be allocated to staff members, advisers, officers or service teams.

The app helps create proposed school groupings that balance:

- the number of schools in each group
- the number of pupils in each group
- the geographic coherence of each group

It is designed as a practical decision-support tool, not as an automated decision-maker. The purpose is to give officers and managers a transparent first-pass allocation that can be reviewed, discussed and refined using professional judgement and local knowledge.

## Business Problem

Local authorities often need to allocate schools to staff for oversight, support, casework, improvement activity or service planning.

Doing this manually can be difficult because the allocation needs to balance several competing priorities:

- each staff member should have a broadly fair number of schools
- pupil numbers should also be considered, because schools vary significantly in size
- schools within a group should be geographically sensible
- the final grouping should be easy to explain and challenge
- managers may need to compare different allocation scenarios

A grouping that is fair by school count may still be unfair by pupil population. Similarly, a grouping that is numerically balanced may be impractical if the schools are widely dispersed.

This app provides a structured way to explore these trade-offs.

## What the App Does

The app allows users to:

- select a local authority
- define the target number of school groups
- generate proposed school allocations
- review group-level balance metrics
- compare school counts and pupil numbers across groups
- inspect the individual school allocation table
- visualise proposed groups on an interactive map

The output is intended to support management discussion and scenario planning.

## Analytical Approach

The app uses a simple sorting and distribution approach to create an initial allocation of schools.

It does not use machine learning. This is intentional. The immediate problem is not a prediction problem; it is a practical allocation and decision-support problem.

The current approach is deliberately lightweight, transparent and easy to explain. It was built as a rapid prototype to show that useful operational tools can be created quickly when the business problem is clear.

More sophisticated optimisation methods could be introduced in future versions, but the current version prioritises clarity, usability and speed of delivery.

## Screenshots

### Map view

<figure>
  <img src="https://raw.githubusercontent.com/pierswalker71/datascience_experiments/main/schools/images/school_allocation_map.png"
       alt="Interactive map showing proposed school allocation groups"
       width="420">
  <figcaption><em>Interactive map showing proposed school allocation groups.</em></figcaption>
</figure>

The map helps users assess whether proposed school groups are geographically sensible.

## Repository Contents

```text
schools/
├── app.py
├── README.md
└── data/
    └── school_data.csv
    └── gov_school_data.csv
└── images/
    └── school_allocation_map.png
    └── school_results.png
    └── school_allocation_score_chart.png
    └── school_allocation_settings.png
    └── school_allocation_suggest_params.png
````

## Running the App

From the repository root:

```bash
cd schools
marimo run app.py
```

## Data Requirements

The app uses two input datasets: a local school roll file and a government school location file.

### 1. Local school roll data

The local school file can be provided as a CSV or Excel file. It should contain, at minimum, the following columns:

- `School`
- `Pupils on Roll`

An example school file is included in the `data/` folder.

### 2. Government school location data

The app also uses official school data downloaded from [Get Information about Schools](https://www.get-information-schools.service.gov.uk/).

This file provides the location and local authority information needed to match schools and plot them geographically. It should include, at minimum, the following columns:

- `LA (name)`
- `EstablishmentName`
- `Easting`
- `Northing`

An example file, `gov_school_data.csv`, is included in the `data/` folder.

The app matches the local school roll data to the government school data so that each school can be assigned location coordinates and included in the grouping and map outputs.
## Outputs

The app produces:

* proposed group allocation for each school
* group-level summary statistics
* comparison of school counts across groups
* comparison of pupil numbers across groups
* interactive geographic map
* school-level allocation table

These outputs are intended to help users review, challenge and refine an allocation proposal.

## Intended Users

This tool is relevant for:

* local authority education teams
* school improvement services
* public-sector analysts
* operational planning teams
* service managers responsible for staff allocation
* data science portfolio reviewers interested in practical decision-support tools

## Limitations

The current version should be treated as a prototype and as a demonstration of a decision-support aid.

It does not claim to produce a mathematically optimal grouping. Final allocations may need to consider additional factors that are not captured in the data, such as:

* staff expertise
* existing relationships with schools
* travel routes and journey times
* school phase or type
* specialist provision
* local political or community boundaries
* current workloads or service priorities

The output should therefore be reviewed alongside professional judgement and local knowledge.

## Potential Improvements

Future development could investigate:

* distance-based clustering
* constrained optimisation
* mixed-integer programming
* travel-time rather than straight-line geography
* manual adjustment of proposed groups
* side-by-side scenario comparison
* additional constraints for school phase, type or specialist provision
* automated generation of a management report

These enhancements would help move the app from a rapid prototype towards a more complete operational planning tool.

## Portfolio Relevance

This project demonstrates applied data science in a public-sector planning context.

It shows how a practical tool can support fairer, clearer and more evidence-led decisions without requiring unnecessary modelling complexity. The value lies in translating a real operational problem into a usable analytical workflow that supports decision-making, transparency and review.

