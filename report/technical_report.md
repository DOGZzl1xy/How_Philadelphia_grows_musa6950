# How Philadelphia Grows: Tracking Gentle Densification with LiDAR, Aerial Imagery and Street Views

**Xuanyu Zhou**
Technical report

---

## Abstract

Philadelphia grows one lot at a time. New rowhouses fill vacant lots, and existing houses gain an additional story,
a change known locally as a pop-up. The city has no record of where and when this growth occurs, because building
permits describe intentions and not outcomes. Airborne LiDAR measures building height accurately but is flown only
every three to four years, whereas aerial imagery is acquired every spring but contains no height information. This study uses
the infrequent, accurate measurement to supervise the frequent one. Three citywide LiDAR flights in 2018, 2022 and
2025 label every building unit as new construction, pop-up or unchanged, and a bi-temporal DINOv3 model learns from
these labels to detect change between two aerial images. In a sealed test on eight ZIP codes and the unseen period
from 2022 to 2025, the model's counts of new construction reach a Pearson correlation of 0.96 with LiDAR counts per
250 m cell, which allows annual imagery to date construction between flights. Pop-ups cannot be detected from above,
with a correlation of 0.42. A vision-language model reading street-level photographs identifies 1,950 buildings that
became taller, although its counts per cell reach a correlation of only 0.54. Across 521,000 units, construction
peaked in 2020, and between the two LiDAR periods the annual rate fell by 26% for new construction and by 33% for
pop-ups. One tenth of the 250 m cells contains 94% of new construction, almost all of it within 1.6 km of a rail
stop. Of the new-construction permits issued from 2018 to 2020, 61% had produced a visible building by 2025.

**Keywords:** gentle densification, LiDAR, aerial imagery, change detection, vision foundation model, street-level
imagery, building permits, Philadelphia

---

## 1. Introduction

Adding homes within the existing city is among the most sustainable ways for a region to grow. Infill and vertical
additions reuse existing streets, transit and utilities, avoid the development of greenfield land, and place residents
where travel and energy use per person are lowest [1]. In Philadelphia this growth is incremental and is often described
as gentle densification. Rowhouses are built on vacant lots, and two-story rowhouses are raised to three or four
stories. These vertical additions, known locally as pop-ups, are sufficiently contested that City Council has
restricted them in parts of the city, including the Brewerytown and Sharswood neighborhoods [2].

No record shows where and when the built fabric actually grows. A building permit records an application and not a
structure. Many permitted projects are never built, and some construction proceeds without a permit.

Two sources observe the city from above. Airborne LiDAR measures building height directly [3], but it is expensive and
has been flown citywide only in 2018, 2022 and 2025. Aerial imagery is acquired every spring, but a photograph contains no height information. This study lets the first source supervise the second. LiDAR provides change labels and a
reference height, and a model learns to identify from each year's imagery which buildings have grown since the last
flight. The same approach has been applied to trees [4], where a DINOv3 model supervised by LiDAR raised the R² of canopy
height estimates from 0.53 to 0.86 [5, 6]. Figure 1 illustrates the main difficulty. New construction changes the
appearance of a lot from above, whereas a pop-up leaves the roof looking the same.

![From above and from the side](figs/story_schematic.png)

*Figure 1. New construction and a pop-up seen from above and from the side. The dashed outline marks the roof of the pop-up, which is unchanged from above.*

Detecting change is more difficult than estimating height. Since the first Siamese networks for change detection [7],
building change detectors have reached F1 scores of 92% to 95% on the LEVIR-CD [8] and WHU-CD [9] benchmarks
[10], in which changes are frequent and accuracy is scored per pixel. Their
scores fall to about 81% when changes are sparse [11] and to 69% in cities not seen during training [12]. Philadelphia presents more difficult conditions. During the test period about 0.2% of units grew, and a pop-up raises an
existing roof by a single story.

Street-level imagery offers a third view and has been used to measure physical change in cities [13]. Photographs taken from vehicles show every story of a house front, but
they cover only the streets that were driven and are repeated only every few years [14]. This study uses them to
search for the vertical additions that cannot be seen from above.

The study addresses two research questions.

- RQ1 asks whether LiDAR can teach a foundation model to detect new construction and vertical additions in annual
  aerial imagery, in ZIP codes and a period absent from training, and at what spatial scale its counts are reliable
  enough to date construction between flights. Reliability is defined as a correlation of at least 0.8 with LiDAR
  counts per 250 m cell.
- RQ2 asks how much, when and where Philadelphia densified between 2018 and 2025, and how this growth relates to rail
  access and to neighborhood income.

The study also compares the permit record with the construction that is visible.

---

## 2. Study area and data

The study area comprises the residential and low- to medium-density mixed-use zoning districts of Philadelphia. It
covers 152.5 km² and contains 526,928 building units in 46 ZIP codes. Rowhouse districts account for 100.0 km²,
detached-house districts for 28.2 km² and mixed-use districts for 24.3 km². The high-density center and the
industrial and special-purpose districts are excluded. Cells of 250 m dominated by high-rise buildings are also
excluded, which leaves 520,903 units for analysis. An analysis unit is a parcel from 2016 linked to the parcels of
2025, and overlapping parcels are merged so that a lot subdivision is not mistaken for construction. Figure 2 shows
the study area and its division into training, validation and test areas. Table 1 lists the data sources.

![Study area and split](figs/split_map.png)

*Figure 2. Study area, divided into 1 km squares for training and validation and eight sealed test ZIP codes.*

*Table 1. Data sources.*

| Data | Coverage | Use |
|---|---|---|
| LiDAR point clouds [15] | 2018, 2022 and 2025 at 15 to 50 points per square meter, 2010 and 2015 at lower density in the training area | Building height, change labels, reference height |
| Aerial orthoimagery [15] | Spring of 2018 to 2020 and of 2022 to 2025 at about 0.23 m, none in 2021, 2010 and 2015 in the training area | Model input |
| Building permits [16] | 257,160 records from 2014 to 2025 | Comparison with construction, candidates for the street-level search |
| Parcels, building footprints and zoning [16] | Citywide | Analysis units, study area |
| American Community Survey five-year estimates by block group [17] | 2015–2019 and 2019–2023 | Income and population change |
| SEPTA transit feed [18] | Network of 2026 | Distance to rail stops |
| Street-level photographs [14] | 2007 to 2026 along driven streets | Search for pop-ups |

Each LiDAR point cloud was converted to a grid of height above ground at 0.5 m resolution with a vegetation mask, in
2,661 tiles. The 2022 point cloud classifies only ground points, so tree canopy was identified from multiple laser
returns. The 2025 flight took place on April 18, after leaf emergence, and its point classes were used in addition.
The 2018 flight is sparse outside the central city, and 331,098 units, or 64%, are covered by both the 2018 and the
2022 flight. The three flights define two periods, 2018–2022 and 2022–2025. Comparisons between the periods use the
322,921 units covered in both. The annual series uses the 261,056 of these units that the model scored in all four target years, which requires LiDAR height on at least 80% of an image window in the earlier year.

---

## 3. Methods

Figure 3 summarizes the workflow. LiDAR provides the labels and the reference height, the model reads pairs of aerial
images, and a sealed test determines how the model's estimates are used.

![Method](figs/method_flow.png)

*Figure 3. Research workflow.*

### 3.1 Change labels from LiDAR

A grid cell was classified as building where its height exceeded 2.5 m and it was not vegetation. For each unit, the
building cells of two flights were compared. New construction was assigned where building cover rose from under 20%
to over 50% of the unit. A pop-up was assigned where at least 30% of the earlier roof area rose by 2.5 m or more.
Demolition was defined as the reverse of new construction. The labels identify 96.6% of the units with a completed
new-construction permit and 87.1% of those with an upward-addition permit in ZIP code 19146, and blind manual review
confirmed 95.5% and 95.7% of the labeled changes in two samples.

### 3.2 Change detection model

Three models were first trained to predict building height from a single image of 2018 and were evaluated on the
imagery of 2022 and 2025 in held-out ZIP codes. Table 2 compares them. The DINOv3 encoder pretrained on 493 million
satellite images and fine-tuned with a DPT decoder [19] was the most accurate and the most stable across years. It
nevertheless detected fewer than half of the pop-ups, and it predicted a median rise of 1.9 m where LiDAR measured
3.8 m. Figure 4 shows an example.

*Table 2. Accuracy of single-image height models in held-out ZIP codes in 2022 and 2025.*

| Model | Pretraining | Mean absolute height error (m) | Recall and precision for new construction (%) | Recall and precision for pop-ups (%) |
|---|---|---|---|---|
| U-Net with ResNet-34 | ImageNet | 1.26 to 2.10 | 88 and 89 | 24 and 32 |
| DINOv3, frozen, linear head | Satellite imagery | 1.75 to 2.39 | 82 and 82 | 26 and 28 |
| DINOv3, fine-tuned, DPT decoder | Satellite imagery | 1.17 to 1.60 | 92 and 91 | 44 and 44 |

![Single-image height example](figs/height_example.png)

*Figure 4. Single-image height estimation on a held-out patch of 128 m in 2022. (a) Aerial image. (b) Predicted height. (c) LiDAR height. (d) Predicted height minus LiDAR height.*

A single image describes a state and not a change. A bi-temporal model trained to regress height differences predicted zero change everywhere, because change is too rare at the pixel level. When the LiDAR height of the
earlier year was added as an input, the model reproduced that height. The final design therefore classifies each
building unit directly.

In the final model, a shared DINOv3 ViT-L/16 encoder [6] reads the image of a LiDAR year and the image of a later
year in windows of 128 m, with the imagery resampled to 0.25 m. A decoder in the style of DPT combines the two
feature maps, their difference, the LiDAR height of the earlier year and the vegetation mask. Features are pooled
over each unit. One classifier head estimates whether the unit grew, and a second head estimates whether the growth
is a pop-up. Both heads are trained with focal loss [20]. A unit that grew without being classified as a pop-up is
counted as new construction. The model was trained on 10,559 pairs of images and LiDAR labels from six periods
between 2010 and 2022 in 37 ZIP codes. Oversampling of positive examples, larger batches and weight averaging were
required for stable training. The final model reached a validation average precision of 0.80 for growth and 0.43 for
pop-ups. A baseline that subtracts the two images reached 0.06 for growth on the same units.

### 3.3 Sealed test and calibration

Eight ZIP codes, covering 15% of the study area, were drawn at random and sealed. The remaining area was divided into
squares of 1 km for training and validation. The 2022–2025 period was excluded from training. The test evaluates
building units at the observed rate of change and compares calibrated counts with LiDAR counts at 100 m, at 250 m and
by block group. A correlation of at least 0.8 at 250 m was set in
advance as the threshold above which model estimates are used between flights.

All settings applied to the test were determined on the validation squares for the 2018–2022 period. The threshold
of each classifier head maximizes the F1 score on validation. Counts are calibrated for each class by a single
factor, defined as validation precision divided by validation recall. The factor is 0.92 for growth, 0.90 for new
construction and 0.66 for pop-ups.

### 3.4 Citywide analysis and street-level search

The final model compared the images of 2019 and 2020 with the LiDAR year 2018, and the images of 2023 and 2024 with
the LiDAR year 2022. The annual series is computed on the fixed set of 261,056 units defined in Section 2.
No imagery exists for 2021, and 2025 is the final LiDAR year. The rates for 2021–22 and for 2025 are therefore the
LiDAR count of the period minus the model estimates of its other years. The second research question is addressed with rates per 1,000 units per
year, maps at 250 m and by block group, the distance to the nearest rail stop, and negative binomial models by block
group. The models include rail distance, income level, income change, population change and the share of rowhouse
units, with the covered unit-years of each block group as exposure. Permits were matched to units by property account number
for the comparison with visible construction.

Street-level photographs were also searched for pop-ups, because an added story is visible from the side. A unit
became a candidate if its pop-up score from the aerial model exceeded the threshold or if it had a permit for an
upward addition. The search for individual buildings also included units with a zoning permit for an addition or new
development. For each candidate, the capture point nearest the lot supplied one photograph for each of four
intervals, namely before the 2018 flight, 2018 to 2019, 2020 to 2023, and 2024 onward. Each photograph was cropped
from the panorama in the direction of the lot. A vision-language model read all dated photographs of a candidate
together and reported whether the building became taller, was newly built, did not change or could not be assessed,
and between which two photographs the change occurred. Gemini 3.8 Flash [21] was used in the cells with the most
detected growth, and the less expensive Gemini Decision 1 [22] in the remaining area. The prompt, the selection of
photographs and the candidate rule were fixed after development in one ZIP code. Counts per 250 m cell were then
compared with LiDAR once in the eight sealed ZIP codes, with the same threshold of 0.8. In this comparison only, a candidate
without usable photographs was assigned the mean result of the assessed candidates from the same source.

---

## 4. Results

### 4.1 Model accuracy in the sealed test

Table 3 reports the sealed test, which covers 62,422 units. Figure 5 compares the model estimates and the LiDAR
counts of new construction per cell.

*Table 3. Results of the sealed test for the 2022–2025 period.*

| Class | Average precision per unit | Correlation at 100 m | Correlation at 250 m | Correlation by block group | Model count | LiDAR count |
|---|---|---|---|---|---|---|
| New construction | Not applicable | 0.90 | 0.96 | 0.97 | 85 | 97 |
| Growth of any kind | 0.68 | 0.82 | 0.91 | 0.94 | 217 | 143 |
| Pop-up | 0.15 | 0.31 | 0.42 | 0.43 | 212 | 46 |

*Note. New construction is derived from the two classifier heads and has no score of its own, so no average precision is reported. Its precision per unit is 72% and its recall is 70%. Each class is calibrated separately, so the model counts of the classes do not sum.*

![Sealed test scatter](figs/round2_scatter.png)

*Figure 5. Calibrated model estimates and LiDAR counts of new construction per 250 m cell in the sealed test. The dashed line marks equality, and the symbol size indicates the number of cells.*

For new construction, model counts correlate with LiDAR counts at 0.96 per 250 m cell, with a 95% bootstrap interval
of 0.67 to 0.98, and the model undercounts by 12%. The result exceeds the threshold of 0.8, so the model is used to
date new construction in 2019, 2020, 2023 and 2024. Precision and recall for single units are about 70%, and results
are therefore reported for cells and block groups.

For pop-ups, the correlation of 0.42 is below the threshold, so pop-ups are taken from LiDAR alone. Two factors
explain this result. An added story is nearly invisible from directly above, and every model tested in this study
performed poorly on pop-ups. Pop-ups were also five times less frequent in the test period than in the validation
data, at 0.07% of units compared with 0.40%, so false detections outnumbered them although recall remained at about
52%. The calibration factor was set at the validation frequency and does not correct for this shift, which is why the
model count is 212 against a LiDAR count of 46.

In answer to the first research question, LiDAR can teach a foundation model to date new construction from annual
imagery at the scale of 250 m cells and block groups. It cannot teach the model to detect added stories, because an
added story leaves the roof unchanged in a vertical photograph.

### 4.2 Amount, timing and location of densification

Table 4 gives the LiDAR-measured rates for the two periods. The annual rate of new construction fell by 26% and the
rate of pop-ups by 33%. In floor area, new construction added about 1.3 million m² in 2018–2022, equivalent to about
10,400 homes, and 0.8 million m² in 2022–2025, equivalent to about 6,800 homes.

*Table 4. LiDAR-measured annual rates per 1,000 units for units covered in both periods.*

| Class | 2018–2022 | 2022–2025 | Decline (%) |
|---|---|---|---|
| New construction | 1.62 | 1.20 | 26 |
| Pop-ups | 1.06 | 0.71 | 33 |
| Demolition | 0.62 | 0.58 | 6 |

Table 5 and Figure 7a show the annual series for new construction. Each year runs from one spring flight to the next.
Construction peaked in 2020, and the rate from 2023 to 2025 was about half the rate of 2020. Because the model
undercounts by about 12%, part of the construction of 2019 and 2020 is attributed to 2021–22. This timing can be
observed only in the years estimated by the model.

*Table 5. New construction per 1,000 units per year on a fixed set of 261,056 units.*

| Year | Rate | Source |
|---|---|---|
| 2019 | 1.77 | Model estimate |
| 2020 | 2.30 | Model estimate |
| 2021–22, annual average | 1.30 | LiDAR minus model estimates |
| 2023 | 0.98 | Model estimate |
| 2024 | 1.43 | Model estimate |
| 2025 | 1.28 | LiDAR minus model estimates |

Growth is spatially concentrated. Only 15% of the 250 m cells recorded any new construction or pop-up, and the top
10% of cells contain 94% of new construction and 90% of pop-ups, as Figure 6 shows. The largest concentrations lie
north of Center City and in South Philadelphia, and ZIP codes 19122, 19121, 19146, 19123 and 19125 lead in new
construction. Mixed-use units densify fastest, followed by rowhouse units, and detached-house areas show almost no
change.

![Maps](figs/rq2_maps_250m.png)

*Figure 6. Annual rates of (a) new construction and (b) pop-ups per 250 m cell from 2018 to 2025, measured by LiDAR. Gray cells recorded no change.*

Growth occurs close to rail. Between 83% and 86% of units lie within 1.6 km of a subway, trolley or regional rail
stop, and these units account for 98% to 99% of new construction. Beyond 1.6 km the rate of new construction in
2018–2022 was 0.14 per 1,000 units per year, compared with 1.93 within 400 m, as shown in Figure 7b. Unadjusted
rates differ little within 1.6 km. Table 6 reports the negative binomial models, which hold income and housing type
constant. In these models, the rate of new construction at 400 to 800 m is 0.57 times the rate within 400 m, and
beyond 1.6 km it is 0.04 times that rate.

The two forms of growth are associated with different neighborhoods, as Figures 7c and 7d show. New construction is
most frequent in the block groups with the lowest incomes, where vacant lots are concentrated, and in block groups
where real incomes rose fastest. The highest income quintile ranks second in the unadjusted rates, at 1.17 per 1,000 units per year compared
with 0.84 to 1.01 in the three middle quintiles, though its 95% confidence interval in Table 6 includes 1. Pop-ups increase with baseline income, and in the models of
Table 6 their rate in the highest quintile is 2.79 times the rate in the middle quintile.

![When, transit, income](figs/rq2_when_transit_income.png)

*Figure 7. Annual rates per 1,000 units. (a) New construction by year on a fixed set of 261,056 units. (b) New construction and pop-ups by distance to the nearest rail stop. (c) New construction by quintile of block groups. (d) Pop-ups by quintile of block groups. Quintiles are formed by baseline income and by change in real income.*

*Table 6. Incidence rate ratios with 95% intervals from negative binomial models of 945 block groups.*

| Variable | New construction | Pop-ups |
|---|---|---|
| Rail stop at 400 to 800 m | 0.57 (0.37 to 0.88) | 0.79 (0.56 to 1.11) |
| Rail stop at 800 to 1,600 m | 0.66 (0.43 to 1.02) | 0.62 (0.44 to 0.88) |
| Rail stop beyond 1,600 m | 0.04 (0.02 to 0.08) | 0.15 (0.09 to 0.24) |
| Income quintile 1, lowest | 2.11 (1.23 to 3.64) | 0.66 (0.43 to 1.00) |
| Income quintile 2 | 1.07 (0.64 to 1.78) | 0.55 (0.36 to 0.85) |
| Income quintile 4 | 1.08 (0.63 to 1.83) | 1.46 (0.96 to 2.20) |
| Income quintile 5, highest | 1.67 (0.99 to 2.83) | 2.79 (1.86 to 4.18) |
| Real income change, per standard deviation | 1.35 (1.13 to 1.60) | 1.45 (1.24 to 1.70) |
| Population change, per standard deviation | 1.16 (0.98 to 1.38) | 1.12 (0.97 to 1.29) |
| Share of rowhouse units | 4.25 (1.06 to 17.00) | 1.77 (0.68 to 4.62) |

*Note. The reference categories are a rail stop within 400 m and income quintile 3.*

In answer to the second research question, gentle densification peaked in 2020 and then slowed. One tenth of the
cells of the residential city contains more than 90% of it, almost all within 1.6 km of rail. New construction is
associated with low and rising incomes, and pop-ups with high incomes.

### 4.3 Permits and visible construction

Table 7 shows the share of permits issued from 2018 to 2020 that resulted in visible construction. Of the
new-construction permits, 61% had produced a new building by 2025. Figure 8 follows the permits year by year on the units scored by the model in every year, and counts a
detection by the model or by LiDAR, so its shares are higher than those of Table 7, which uses LiDAR labels alone.
About half of the new-construction permits issued in 2018 and 2019 show construction within one year, and 70% to 80%
within four years. In the
opposite direction, 3.6% of new construction in 2018–2022 and 6.8% in 2022–2025 had no related permit on the parcel.
The corresponding shares for pop-ups are 4.4% and 9.1%. When permits on adjacent parcels are counted, these shares
are halved, which indicates that part of the remainder results from parcel matching.

*Table 7. Permits issued from 2018 to 2020 with visible construction on the unit.*

| Permit type | Units | Visible by 2022 (%) | Visible by 2025 (%) |
|---|---|---|---|
| New construction | 2,754 | 58 | 61 |
| Upward addition | 497 | 65 | 67 |

![Time to detection](figs/rq3_time_to_detection.png)

*Figure 8. Share of new-construction permits with construction detected by the model or by LiDAR, by number of years after issue. No imagery exists for 2021, so no construction can be detected in that year.*

In summary, about 60% of new-construction permits result in visible construction by 2025, and about half of
those issued in 2018 and 2019 do so within one year, while a small share of visible change lacks a permit. The permit record therefore describes what is built with a delay.

### 4.4 Pop-ups in street-level photographs

In the sealed ZIP codes, 917 candidates were examined, and 61% of them had photographs on both sides of the
2018–2025 interval. Counts from street-level photographs per 250 m cell correlate with the LiDAR pop-ups of both
periods at 0.54, with a 95% interval of 0.39 to 0.66, compared with 0.42 for the aerial model. The block-group correlation reaches 0.67, still short of the 0.8 threshold. Three factors limit these counts. About four in ten candidates
in these ZIP codes lack a pair of photographs from before 2020 and from 2024 onward. An addition set back from the facade is hidden
from a camera positioned a few meters in front of it. Outside its training area, the aerial model proposes few true
pop-ups, and 4% of its candidates are assessed as taller, compared with 24% of the candidates with an upward-addition
permit. Pop-up counts are therefore taken from LiDAR.

The search identifies individual buildings. Of 23,819 candidates, 16,738 had photographs on both sides of the
interval and were assessed, which is 70%. In the 571 cells where the aerial model detects growth in at least three buildings, Gemini 3.8 Flash marked 1,538 buildings as taller. In the remaining area, Gemini Decision 1 marked an additional 412 at one eighth of the cost. Figure 9 shows the 1,950 buildings. Of these, 641 first appear taller in the
photographs of 2018 to 2019, 441 in those of 2020 to 2023 and 868 in those from 2024 onward. In a blind manual
review of 58 buildings marked by Gemini 3.8 Flash, 47 were added stories or taller replacement buildings, 10 were
new buildings on previously vacant lots and 1 was incorrect. The precision for added stories and taller replacements is therefore 81%, with a 95% interval
of 69% to 89%, and 57 of the 58 buildings were taller or new. On a set of 80 buildings assessed manually, Gemini Decision 1 agreed with the manual assessment of whether a
building changed in 87% of cases, compared with 95% for Gemini 3.8 Flash. Across the study area, which includes the training area of the aerial model, 45% of the candidates with an
upward-addition permit were assessed as taller, compared with 10% of the candidates selected by the model score
alone.

![Buildings seen taller from the street](figs/street_map.png)

*Figure 9. Buildings identified as taller in street-level photographs between 2018 and 2025.*

---

## 5. Discussion

The model converts three LiDAR surveys into an annual series of new construction for half a million units. This
series makes it possible to measure both the timing of growth and the delay between permit and construction, and each new spring of imagery can be compared with the most recent LiDAR survey without new labels. The vision-language model provides building-level identification. LiDAR counts pop-ups per cell every few years, whereas
street-level photographs show which house grew and between which photographs.

Added stories are not visible from directly above, regardless of the model. Street-level photographs show the
additional story, but only on streets photographed in the relevant years, so they identify pop-ups without providing
counts. Shadow length may carry information on height if the sun position of each flight is supplied to the model,
and this remains to be tested. Counts of rare changes also require recalibration when their frequency shifts,
preferably against each new LiDAR flight.

For the city, the results show densification near rail and on vacant lots in the urban core, at a slowing pace and
within a small share of the city. The slowdown coincides with the pandemic, with higher interest rates from 2022,
and with the reduction of the ten-year tax abatement for new homes on January 1, 2022, which developers anticipated
with a record number of permit applications in 2021 [23]. Of the permits issued in 2021, 27% showed construction
within one year, compared with about half of those issued in 2018 and 2019, which is consistent with projects
permitted in that year being delayed. New construction concentrates in low-income areas with
rising incomes, which is consistent with gentrification pressure. Pop-ups, the subject of the height restrictions,
concentrate in higher-income areas.

The study has several limitations. The results apply to cells and block groups and not to single buildings, and
trends in pop-ups rest on two LiDAR periods. Coverage is incomplete, because the 2018 flight covers 64% of units and
the street-level search reaches only buildings photographed both before 2020 and from 2024 onward. The relationships
with rail and income are associations and do not establish causes.

The results are published as a website with an interactive map at https://musa6950-philly-growth.xuanyuzhou.org. Its
question-answering assistant is a language model with tools that read only the aggregated tables.

---

## 6. Conclusion

Philadelphia grows one lot at a time, and the location and timing of this growth have not previously been recorded.
Supervising aerial imagery with LiDAR is effective for new construction. In a single test on unseen ZIP codes and an unseen period, the model's counts reach a correlation of 0.96 with LiDAR per 250 m cell, and the model dates
construction in the years between flights. The approach is not effective for added stories, because an added story
leaves the roof unchanged in a vertical photograph. Street-level photographs identify them one building at a time, with 1,950 buildings identified to date. The resulting record shows a peak in 2020, a subsequent slowdown, growth concentrated near
rail and in one tenth of the residential city, and a permit record that largely corresponds to what was built. New
buildings can be observed from above, whereas added stories have to be found from the street.

---

## Data and code availability

The code and the website are available at https://github.com/DOGZzl1xy/How_Philadelphia_grows_musa6950. The
repository documents each stage of the analysis and the sources and download dates of all inputs. The LiDAR data,
aerial imagery, permits, parcels, census data and transit feed are public. The street-level photographs belong to
Google and are not redistributed. The DINOv3 weights are released by Meta under the DINOv3 License and are available
from Meta on request. The raw data, which amount to about 300 GB, and the model checkpoints are not included in the
repository.

## References

1. Ewing, R., Cervero, R. (2010). Travel and the built environment: A meta-analysis. *Journal of the American Planning Association*, 76(3), 265–294.
2. City of Philadelphia (2023). Bill No. 230574, Brewerytown–Sharswood overlay district.
3. Murakami, H., Nakagawa, K., Hasegawa, H., Shibata, T., Iwanami, E. (1999). Change detection of buildings using an airborne laser scanner. *ISPRS Journal of Photogrammetry and Remote Sensing*, 54(2–3), 148–152.
4. Tolan, J., et al. (2024). Very high resolution canopy height maps from RGB imagery using self-supervised vision transformer and convolutional decoder trained on aerial lidar. *Remote Sensing of Environment*, 300, 113888.
5. Meta AI and World Resources Institute (2026). *Canopy Height Maps v2.* https://ai.meta.com/blog/world-resources-institute-dino-canopy-height-maps-v2/
6. Siméoni, O., et al. (2025). *DINOv3.* arXiv:2508.10104.
7. Daudt, R. C., Le Saux, B., Boulch, A. (2018). Fully convolutional Siamese networks for change detection. *IEEE International Conference on Image Processing*, 4063–4067.
8. Chen, H., Shi, Z. (2020). A spatial-temporal attention-based method and a new dataset for remote sensing image change detection. *Remote Sensing*, 12(10), 1662.
9. Ji, S., Wei, S., Lu, M. (2019). Fully convolutional networks for multisource building extraction from an open aerial and satellite imagery data set. *IEEE Transactions on Geoscience and Remote Sensing*, 57(1), 574–586.
10. Zhu, D., Huang, X., Huang, H., Shao, Z., Cheng, Q. (2024). *ChangeViT: Unleashing plain vision transformers for change detection.* arXiv:2406.12847.
11. Wang, Y., et al. (2026). *Multi-modal building change detection for large-scale small changes: Benchmark and baseline.* arXiv:2603.19077.
12. Pang, C., Wu, J., Ding, J., Song, C., Xia, G.-S. (2023). Detecting building changes with off-nadir aerial images. *Science China Information Sciences*, 66(4), 140306.
13. Naik, N., Kominers, S. D., Raskar, R., Glaeser, E. L., Hidalgo, C. A. (2017). Computer vision uncovers predictors of physical urban change. *Proceedings of the National Academy of Sciences*, 114(29), 7571–7576.
14. Google. Street View imagery of Philadelphia, 2007–2026.
15. PASDA. Philadelphia LiDAR and aerial photography, 2010–2025.
16. City of Philadelphia. L&I permits, parcels, building footprints and zoning base districts, OpenDataPhilly.
17. U.S. Census Bureau. American Community Survey 5-year summary files, 2015–2019 and 2019–2023.
18. SEPTA (2026). GTFS public feed.
19. Ranftl, R., Bochkovskiy, A., Koltun, V. (2021). Vision transformers for dense prediction. *IEEE/CVF International Conference on Computer Vision*, 12159–12168.
20. Lin, T.-Y., Goyal, P., Girshick, R., He, K., Dollár, P. (2017). Focal loss for dense object detection. *IEEE International Conference on Computer Vision*, 2999–3007.
21. Google (2026). Gemini 3.8 Flash, vision-language model.
22. Google (2026). Gemini Decision 1, Gemini Decisions API. https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/
23. Axios Philadelphia (January 7, 2022). *Philly construction permits soar ahead of tax abatement changes.* https://www.axios.com/local/philadelphia/2022/01/07/philadelphia-tax-abatement-permit-applications
