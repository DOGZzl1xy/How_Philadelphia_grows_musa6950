# How Philadelphia Grows: Tracking Gentle Densification with LiDAR, Aerial Imagery and Street Views

**Xuanyu Zhou**

---

## Abstract

Philadelphia grows one lot at a time, through new rowhouses on vacant lots and added stories on existing houses, and
no record shows where and when this growth occurs. This study lets the city's rare LiDAR flights teach a model to
read growth from the aerial photographs taken every spring. In a sealed test, the model's counts of new construction
reach a correlation of 0.96 with LiDAR counts, so annual imagery can date construction between flights. Added stories
cannot be seen from above, and street-level photographs read by a vision-language model identify 1,950 buildings that
became taller. Construction peaked in 2020 and then slowed, and 94% of it stands in one tenth of the residential
city, almost all within 1.6 km of a rail stop.

**Keywords:** gentle densification, LiDAR, aerial imagery, change detection, street-level imagery, building permits,
Philadelphia

---

## A city that grows one lot at a time

Philadelphia rarely grows in towers. It grows in two small ways. A vacant lot becomes a rowhouse, or a two-story
rowhouse gains a third story, a change known locally as a pop-up. Planners call this gentle densification. Figure 1
shows one 256 m square in the spring of 2018 and in the spring of 2025. Between the two photographs, 60 new
buildings rose on its vacant lots.

![One square in 2018 and 2025](figs/story_square.png)

*Figure 1. One 256 m square of Philadelphia in the aerial photographs of (a) spring 2018 and (b) spring 2025.*

This growth is among the most sustainable ways for a region to add homes. Housing built inside the existing city
reuses its streets, transit and utilities, avoids the development of greenfield land, and places residents where
travel and energy use per person are lowest [1]. It is also contested. Pop-ups change the roofline of a rowhouse
block, and City Council has restricted them in parts of the city, including the Brewerytown and Sharswood
neighborhoods [2].

Despite this attention, no record shows what was actually built. A building permit records an application and not a
structure. Some permitted projects are never built, and some construction proceeds without a permit. This study
therefore asks where Philadelphia grows, how much, and when.

## Three ways to see a city

The city can be observed in three ways, and each of them misses something. A laser scanner flown over the city,
known as LiDAR, measures the height of every roof directly. It is expensive, and during the study period Philadelphia flew it only in 2018, 2022 and 2025 [3]. Aerial photographs are taken every spring at a resolution of about 0.23 m, which is
sharp enough to show a single rowhouse, but a photograph taken from directly above contains no height. Street-level
photographs taken from cars show every story of a house front [4], but only on the streets that were driven, and
only every few years.

The idea of this study is to let the rare and accurate source teach the frequent one. The LiDAR flights show which
buildings grew between them, and a model learns from these examples to recognize growth in a pair of aerial
photographs. Once trained, the model compares each new spring of imagery with the most recent flight and dates the
construction in between. The same strategy has been applied to trees, where a model supervised by LiDAR estimates
canopy height from imagery alone [5].

## Teaching photographs to see growth

The study covers the residential and low- to medium-density mixed-use districts of Philadelphia, which contain about
521,000 building units. A unit is one building lot. For every unit, the heights of two LiDAR flights were compared. A
unit is labeled as new construction where building cover rose from under 20% to over 50% of the lot, and as a pop-up
where at least 30% of the earlier roof rose by 2.5 m or more. Blind manual review confirmed more than 95% of these
labels, and no training label was made by hand.

The model starts from DINOv3, a vision foundation model that Meta pretrained on 493 million satellite images [6]. For each 128 m window it receives the aerial photograph of a LiDAR year, the height that LiDAR measured in that year,
and the photograph of a later spring. It then estimates for every unit whether the unit has grown and whether the
growth is a pop-up. Training used 10,559 examples in 37 ZIP codes, from six pairs of LiDAR flights between 2010 and 2022 that include the earlier flights of 2010 and 2015.

The test was fixed before training. Eight ZIP codes drawn at random and the entire 2022–2025 period were sealed, so
that the model was tested on places and years absent from training. The model's estimates were to be used between
flights only where its counts per 250 m cell reached a correlation of at least 0.8 with the LiDAR counts.

## One test, two answers

Table 1 gives the result of the sealed test. For new construction, the model's counts per 250 m cell correlate with
the LiDAR counts at 0.96, and the model finds 12% fewer buildings than LiDAR. Precision and recall for single units
are about 70%, so results are reported for cells and neighborhoods and not for single houses. This accuracy is
sufficient to date new construction in 2019, 2020, 2023 and 2024, years without a flight.

*Table 1. Sealed test in eight ZIP codes for the 2022–2025 period.*

| Class | Correlation at 100 m | Correlation at 250 m | Correlation by block group | Model count | LiDAR count |
|---|---|---|---|---|---|
| New construction | 0.90 | 0.96 | 0.97 | 85 | 97 |
| Pop-ups | 0.31 | 0.42 | 0.43 | 212 | 46 |

For pop-ups the answer is the opposite. The correlation is 0.42, and the model counts 212 pop-ups where LiDAR
measured 46. Figure 2 shows the reason. New construction changes the appearance of a lot from above, whereas a pop-up
adds a story beneath a roof that looks the same as before. None of the aerial models tested in this study detected pop-ups reliably.

![From above and from the side](figs/story_schematic.png)

*Figure 2. New construction and a pop-up seen from above and from the side. The dashed outline marks the roof of the pop-up, which is unchanged from above.*

## Down to the street

What cannot be seen from above is plain from the side. Figure 3 shows one row of houses photographed from the street
in 2016, 2018 and 2019. Scaffolding goes up, and a two-story house gains a third story.

![One row of houses from the street](figs/story_street.png)

*Figure 3. One row of houses in the street-level photographs of (a) 2016, (b) 2018 and (c) 2019. The added story is marked in orange.*

The search began with candidates. A unit became a candidate if the aerial model gave it a high pop-up score or if it
held a permit for an addition or new development [7]. For each of the 23,819 candidates, the dated photographs taken
nearest the lot were read together by Gemini, a vision-language model [8, 9], which reported whether the building
became taller and between which two photographs the change occurred. Photographs from both before and after the
change existed for 16,738 candidates, and among these the model marked 1,950 buildings as taller, which Figure 4
shows. In a blind manual
check of 58 marked buildings, 47 were added stories or taller replacement buildings, 10 were new buildings on vacant
lots and 1 was incorrect.

Street-level photographs identify individual buildings, but they cannot count them reliably. In the sealed ZIP codes their counts per
250 m cell reach a correlation of 0.54 with LiDAR. About four in ten candidates there lack a photograph on one side
of the change, and an addition set back from the facade is hidden from the street. Totals of pop-ups are therefore
taken from LiDAR, and the street supplies the individual houses.

![Buildings seen taller from the street](figs/street_map.png)

*Figure 4. Buildings identified as taller in street-level photographs between 2018 and 2025.*

## When, where and for whom the city grew

With photographs filling the years between flights, the timing of growth becomes visible. As Figure 5a shows,
construction peaked in 2020 at 2.30 new buildings per 1,000 units per year, and from 2023 to 2025 it ran at about
half that rate. Between the periods 2018–2022 and 2022–2025, the annual rate measured by LiDAR fell by 26% for new
construction and by 33% for pop-ups. At 123 m² of new floor area per home, the average of the permits that state a number of homes, new construction added the equivalent of about 10,400 homes in the first period and 6,800 in the second. The slowdown coincides with the pandemic, with higher interest rates from 2022, and
with the reduction of the ten-year tax abatement for new homes at the start of 2022 [10].

![When, where and for whom](figs/story_city.png)

*Figure 5. Annual rates per 1,000 units. (a) New construction by year. No imagery exists for 2021, and the rates for 2021–22 and 2025 are the LiDAR count of the period minus the model estimates of its other years. (b) New construction by distance to the nearest rail stop. (c) New construction and pop-ups from 2018 to 2025 by income quintile of block groups, from the lowest incomes in Q1 to the highest in Q5.*

Growth is concentrated, as Figure 6 shows. Only 15% of the 250 m cells recorded any change, and one tenth of the
cells contains 94% of new construction and 90% of pop-ups. The largest clusters lie north of Center City and in South
Philadelphia. Growth also stays close to rail [11]. Units within 1.6 km of a subway, trolley or regional rail stop
account for 98% to 99% of new construction. In 2018–2022 the rate within 400 m of a stop was 1.93 per 1,000 units
per year, and beyond 1.6 km it was 0.14.

![Maps](figs/rq2_maps_250m.png)

*Figure 6. Annual rates of (a) new construction and (b) pop-ups per 250 m cell from 2018 to 2025, measured by LiDAR. Gray cells recorded no change.*

The two kinds of growth occur in different neighborhoods [12]. New construction is most frequent in the block groups
with the lowest incomes, where vacant lots are concentrated, and pop-ups increase with income, as Figure 5c shows.
In models that hold rail access and housing type constant, the rate of new construction in the lowest income
quintile is 2.11 times the rate in the middle quintile, and the rate of pop-ups in the highest quintile is 2.79
times the rate in the middle quintile. New construction is also more frequent where real incomes rose fastest, which
is consistent with gentrification pressure.

## What the permits record

The same record can be set against the permits. Of the new-construction permits issued from 2018 to 2020, 61% had
produced a visible building by 2025. About half of the permits issued in 2018 and 2019 showed construction within
one year. For the permits issued in 2021, when developers filed a record number of applications ahead of the change
in the tax abatement [10], that share was 27%. In the opposite direction, 3.6% of new construction in 2018–2022 and
6.8% in 2022–2025 stood on a parcel with no related permit. The permit record therefore describes intentions. It runs ahead of construction, includes projects that have not been built, and misses a small share of what is built.

## Conclusion

Three instruments together give Philadelphia a record of its own growth. LiDAR measures height every few years, and aerial photographs, taught by LiDAR, date new construction every spring without new labels. Street-level photographs identify added stories one building at a time. The record shows a city that
densifies near rail and on the vacant lots of its core, at a slowing pace and within a small share of its area.
Pop-ups, the subject of the height restrictions, concentrate in higher-income neighborhoods, whereas new
construction concentrates where incomes are low and rising. New buildings can be observed from above, whereas added
stories have to be found from the street.

## Data and code availability

The results can be explored on an interactive map at https://musa6950-philly-growth.xuanyuzhou.org. The code and
the technical report, which documents the full methods and tests, are available at
https://github.com/DOGZzl1xy/How_Philadelphia_grows_musa6950. The LiDAR data, aerial imagery, permits, parcels,
census data and transit feed are public. The street-level photographs belong to Google and are not redistributed.
The DINOv3 weights are released by Meta under the DINOv3 License and are available from Meta on request.

## References

1. Ewing, R., Cervero, R. (2010). Travel and the built environment: A meta-analysis. *Journal of the American Planning Association*, 76(3), 265–294.
2. City of Philadelphia (2023). Bill No. 230574, Brewerytown–Sharswood overlay district.
3. PASDA. Philadelphia LiDAR and aerial photography, 2010–2025.
4. Google. Street View imagery of Philadelphia, 2007–2026.
5. Tolan, J., et al. (2024). Very high resolution canopy height maps from RGB imagery using self-supervised vision transformer and convolutional decoder trained on aerial lidar. *Remote Sensing of Environment*, 300, 113888.
6. Siméoni, O., et al. (2025). *DINOv3.* arXiv:2508.10104.
7. City of Philadelphia. L&I permits, parcels, building footprints and zoning base districts, OpenDataPhilly.
8. Google (2026). Gemini 3.8 Flash, vision-language model.
9. Google (2026). Gemini Decision 1, Gemini Decisions API. https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/
10. Axios Philadelphia (January 7, 2022). *Philly construction permits soar ahead of tax abatement changes.* https://www.axios.com/local/philadelphia/2022/01/07/philadelphia-tax-abatement-permit-applications
11. SEPTA (2026). GTFS public feed.
12. U.S. Census Bureau. American Community Survey 5-year summary files, 2015–2019 and 2019–2023.
