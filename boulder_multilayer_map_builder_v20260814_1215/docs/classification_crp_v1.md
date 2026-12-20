standard ranges clustering (classification) titles with reference to official, 

yes, But we have to make a methodological point clear: **For all variables CRP a single, universal standard that labels such as «Cold», «Dry», «the High Rise» and «Critical crisis» It does not exist with fixed boundaries.** the World Meteorological Organization, Temperature, Standardizes humidity and wind in terms of measurement, But for qualitative labeling all of them, it does not provide the same general boundaries. Therefore, the most appropriate method is to use the related official standard for each domain and the boundaries lacking the global standard, expressly as «Operational Classification of the Project» to be introduced. ([World Meteorological Organization][1])

## 1. Temperature Classification

For the temperature, It is better than the previous and relatively arbitrary boundaries, From the thresholds of climate indicators WMO/ETCCDI to be used. These indicators are zero boundaries, 5, 10, 25, 30 and 35 Celsius Degree in Ice Indicators, Summer Day, The day is hot and the day is hot. ([ETRP Moodle Site][2])

Suggested classification for average temperature of each CRP field:

| Title of CRP  |            Temperature range | Standard basis                                    |
| ---------- | --------------------: | -------------------------------------------------- |
| Ice and ice    |         (T<0^\circ C) | Frost Day Threshold in ETCCDI                       |
| Very cold  |   (0\leq T<5^\circ C) | Average Temperature Thresholds Less Than 5 Degree in Cliimpact |
| Cold        |  (5\leq T<10^\circ C) | 5 and 10 grade thresholds in Climpact                 |
| Moderate      | (10\leq T<25^\circ C) | Distance between threshold 10 grade and "Summer Day"         |
| Warm        | (25\leq T<30^\circ C) | Summer Day Threshold, (TX>25^\circ C)               |
| Very hot  | (30\leq T<35^\circ C) | Index (TX\geq30^\circ C)                            |
| Extreme heat |     (T\geq35^\circ C) | Index (TX\geq35^\circ C)                            |

This classification is used for hourly records or interval averages, while the main ETCCDI indicators are usually defined on a daily minimum or maximum basis. Therefore, boundary naming is standard-based, but its application to a six-hour average is an operational adaptation for CRP.

For long-term statistical analysis, it is best to define "unusual cold" and "unusual hot" based on local percentiles:

[
T \leq P_{10}
\quad\Rightarrow\quad
\text{unusual cold}
]

[
T \geq P_{90}
\quad\Rightarrow\quad
\text{unusual warmth}
]

Because because ETCCDI For cold and hot nights and days it uses the 10th and 90th percentiles of the reference period. ([Climdex][3])

## 2. Moisture Classification

For relative humidity, WMO has a standard measurement definition and method, But the general and official category «Very dry, Dry, Wet and very moist» Does not provide with fixed boundaries. As well as NOAA It states that to express feelings of dryness or discomfort, The dew point is a more appropriate indicator of relative humidity; Because because RH It depends on air temperature. ([World Meteorological Organization][1])

So two separate columns are recommended:

### A. Air saturation status based on RH

This classification should be referred to as **CRP Operating Classification**, not the official WMO standard:

| Title of CRP           |        Range of RH |
| ------------------- | ---------------: |
| Very low relative humidity |         (RH<30%) |
| Low relative humidity       | (30%\leq RH<50%) |
| Average relative humidity    | (50%\leq RH<70%) |
| High relative humidity     | (70%\leq RH<85%) |
| Close to saturation      |      (RH\geq85%) |

It is best not to use the term "dry" based on RH alone, because for example, RH equal to 50% does not represent the same amount of water vapor in hot and cold weather.

### b. Humidity status of air based on dew point

Official boundaries–Guidance NWS For the dew point are: Less than or equal 55°F Dry and comfortable, 55 to 65°F Face to Sharji, And at least 65°F Very moist and annoying. ([National Weather Service][4])

Convert to Celsius:

| Title of CRP           |               Dew point |
| ------------------- | ----------------------: |
| Dry or comfortable         |   (T_d\leq12.8^\circ C) |
| Wet or wet. | (12.8<T_d<18.3^\circ C) |
| Very moist or humid |   (T_d\geq18.3^\circ C) |

If the dew point is not present in the current data, it can be calculated from temperature and RH; but since the user has asked the code not to be changed, the column RH is retained for now and should be written in the documentation that its titles are "relative saturation state", not absolute humidity of the air.

## 3. Wind Intensity Classification

For wind, the most appropriate official reference is the Beaufort scale. This scale is used by weather services, including the Met Office, to describe wind intensity. ([Met Office][5])

| The Beaufort Number | The proposed CRP title |              Wind speed |
| ---------: | ------------------ | --------------------: |
|          0 | Quiet               |     (0\leq V<0.5,m/s) |
|          1 | Light air           |   (0.5\leq V<1.6,m/s) |
|          2 | Light breeze           |   (1.6\leq V<3.4,m/s) |
|          3 | Gentle breeze         |   (3.4\leq V<5.5,m/s) |
|          4 | Moderate breeze         |   (5.5\leq V<8.0,m/s) |
|          5 | Fresh breeze          |  (8.0\leq V<10.8,m/s) |
|          6 | Strong wind            | (10.8\leq V<13.9,m/s) |
|          7 | Very strong wind      | (13.9\leq V<17.2,m/s) |
|          8 | Mild storm        | (17.2\leq V<20.8,m/s) |
|          9 | Strong storm          | (20.8\leq V<24.5,m/s) |
|         10 | Severe Storm         | (24.5\leq V<28.5,m/s) |
|         11 | Very severe storm.   | (28.5\leq V<32.7,m/s) |
|         12 | The wind is stormy.      |       (V\geq32.7,m/s) |

For CRP it is possible to keep this 13 category without merging. If the number of statuses becomes too much, the following standard-base integration can be used:

| Compact title CRP | Beaufort numbers |                     Speed |
| --------------- | -----------: | -----------------------: |
| Quiet            |            0 |            Less than (0.5) |
| Light Wind         |          1–2 |   (0.5) to less than (3.4) |
| Moderate wind       |          3–4 |   (3.4) to less than (8.0) |
| Strong wind        |          5–6 |  (8.0) to less than (13.9) |
| Very strong wind.  |          7–9 | (13.9) to less than (24.5) |
| Stormy          |        10–12 |         Minimum (24.5,m/s) |

This compact version continues to be traceable directly to Beaufort floors.

## 4. Wind direction



Vector components are used to identify the direction:

[
u=-V\sin\theta,\qquad v=-V\cos\theta
]

WMO To measure surface wind and higher layers wind, It has separate official chapters in the Guide to Observation Tools and Methods. ([World Meteorological Organization][1])

Wind direction clustering can be in accordance with the meteorological contract to **8 The Main Direction** He turned it around. In this contract, Angle shows wind **Which direction does it blow from?**, Not which way it’s headed. For the sample, (0^\circ) The wind from the north and (180^\circ) It means wind from the south. The U.S. National Weather Service also provides wind direction «The direction from which the wind blows» It reports with eight points of the compass. ([National Weather Service][11])

## Proposed Classification in 8 Directions

Each central direction has a segment (45^\circ); therefore the boundary of each floor is located at a distance (22.5^\circ) from the central direction.

| Code code | Title of Persian         | The English Code |                                                       Meteorological Angle Range |
| -: | ------------------- | ---------- | --------------------------------------------------------------------------: |
|  0 | Directions from the north.     | `N`        | (337.5^\circ \leq \theta < 360^\circ) or (0^\circ \leq \theta < 22.5^\circ) |
|  1 | Directions from the Northeast | `NE`       |                                       (22.5^\circ \leq \theta < 67.5^\circ) |
|  2 | Direction from the east.      | `E`        |                                      (67.5^\circ \leq \theta < 112.5^\circ) |
|  3 | Directions from the southeast | `SE`       |                                     (112.5^\circ \leq \theta < 157.5^\circ) |
|  4 | Directions from the south.     | `S`        |                                     (157.5^\circ \leq \theta < 202.5^\circ) |
|  5 | Directions from the southwest | `SW`       |                                     (202.5^\circ \leq \theta < 247.5^\circ) |
|  6 | Direction from the west.      | `W`        |                                     (247.5^\circ \leq \theta < 292.5^\circ) |
|  7 | Direction from the northwest. | `NW`       |                                     (292.5^\circ \leq \theta < 337.5^\circ) |

These eight titles can be recorded directly in the CRP table as the state of the wind direction domain.

## Calm state or no valid direction

When the wind speed is almost zero, Wind direction is not physically stable or meaningful. The National Weather Service is also in a calm wind state, Records direction as zero or relaxed state. ([National Weather Service][11])

In addition to the eight directions, it is recommended that there be an independent mode:

| Code code | Title             | Proposed Wager |
| -: | ----------------- | -----------: |
|  8 | Calm; Invalid Direction |  (V<0.5,m/s) |

The threshold (0.5,m/s) is consistent with the relaxed state boundary on the Beaufort scale. In this case, the value (0^\circ) should not be interpreted as "from the north", since zero may merely indicate a lack of valid direction.

As a result, in terms of implementation of the dataset, it is better to have the wind direction column practically **9 status**:

```text
CALM
N
NE
E
SE
S
SW
W
NW
```

But if the definitive requirement is to be exactly eight floors, the quiet records are first separated or removed, and only valid speed records are classified in eight directions.

## Computational rule

For the normalized angle:

[
\theta_n=\theta \bmod 360
]

The direction numerical code is obtained from the following relationship:

[
k=
\left\lfloor
\frac{\theta_n+22.5}{45}
\right\rfloor
\bmod 8
]

Map of the Codes:

```text
0 → N
1 → NE
2 → E
3 → SE
4 → S
5 → SW
6 → W
7 → NW
```

## Samples

|        Angle | Floor floor                |
| -----------: | ------------------- |
|    (0^\circ) | Directions from the north.     |
|   (20^\circ) | Directions from the north.     |
| (22.5^\circ) | Directions from the Northeast |
|   (45^\circ) | Directions from the Northeast |
|   (90^\circ) | Direction from the east.      |
|  (135^\circ) | Directions from the southeast |
|  (180^\circ) | Directions from the south.     |
|  (225^\circ) | Directions from the southwest |
|  (270^\circ) | Direction from the west.      |
|  (315^\circ) | Direction from the northwest. |
|  (359^\circ) | Directions from the north.     |




## 5. Classification of pitch slope

The previous slope boundaries i.e. 3, 8, 15, and 30 degrees did not conform to a single standard. For formal consistency, FAO classes can be used to assess and classify the terrain. One of the official FAO guides provides the following classes: less than 7, 7 to 15, 15 to 20, 20 to 25, 25 to 30, 30 to 40 and more than 40 degrees. ([FAOHome][6])

| Title of CRP           |           Tilt by degree |
| ------------------- | ------------------------: |
| Low slope              |               (S<7^\circ) |
| Average slope           |  (7^\circ\leq S<15^\circ) |
| Lots of steepness.            | (15^\circ\leq S<20^\circ) |
| The steep slope             | (20^\circ\leq S<25^\circ) |
| Very steep slope       | (25^\circ\leq S<30^\circ) |
| Extreme slope            | (30^\circ\leq S<40^\circ) |
| Incredibly extreme slope |           (S\geq40^\circ) |

The FAO provides another classification for topography in the LCCS system, which is in percentage slope and defines "flat to almost flat" from zero to two percent ([FAOHome][7])

To avoid mixing, one of two methods should be selected in CRP. Given that the current file stores slope by degrees, the FAO degree table is more suitable.

Convert Grade to Percent Tilt:

[
S_{%}=100\tan(S_{\degree})
]

## 6. Classification of Height

Previous relative height boundaries i.e. 100, 250 and 400 meters were not an official global standard. For height, there are two valid options.

### Option 1: Absolute height based on UNEP-WCMC/FAO floors

The UNEP-WCMC mountain definition, also used by FAO Mountain Partnership, combines elevation and slope in the following classes: heights of at least 4500 meters; 3500 to 4500; 2500 to 3500; 1500 to 2500 with slopes of at least 2 degrees; 1000 to 1500 with slopes of at least 5 degrees or high local unevenness; and 300 to 1000 meters along with local elevation ranges of at least 300 meters. ([FAOHome][8])

For Boulder Regional CRP, the simplified classification and absolute height standard can be:

| Title                  | Height from average sea level |
| ---------------------- | -----------------------: |
| Low altitude           |                (h<300,m) |
| Average height           |       (300\leq h<1000,m) |
| High altitude            |      (1000\leq h<1500,m) |
| Mountain high altitude        |      (1500\leq h<2500,m) |
| High mountain altitude   |      (2500\leq h<3500,m) |
| Very high altitude      |      (3500\leq h<4500,m) |
| Extremely high altitude. |            (h\geq4500,m) |

But these boundaries are global for scale. Boulder's 9 square kilometer area is likely to be mostly placed on one or two floors, and does not create enough local differentiation.

### Option 2: Local relative prominence

For a local map, it is better to use a more accurate title of *local relative prominence* instead of "height":

[
R_h=h-h_{\min,\mathrm{ROI}}
]

In defining some mountain classes, UNEP-WCMC uses the local elevation range 300 m in a radius of seven km. Thus the official defensible boundary for local ruggedness is the value 300 m. ([FAOHome][9])

The proposed classification:

| Title of CRP           | Relative prominence in the range |
| ------------------- | ---------------------: |
| Low local ruggedness    |            (R_h<100,m) |
| Moderate local ruggedness |    (100\leq R_h<300,m) |
| Lots of local roughness  |         (R_h\geq300,m) |

In this table only the 300 meter boundary directly relies on the UNEP-WCMC definition; the 100 meter boundary is an operational sub-division of the project. Therefore, the article should be written as follows:

> The local prominence of at least 300 meters was classified as "high" according to the UNEP-WCMC local unevenness criterion; intervals less than 300 meters were divided into two subcategories to increase the resolution at the local scale of the project.

The previous headings “Low, Medium, High and Very High Relative Height” are best changed to “Low, Medium and High Local Anisoence”.

## 7. State of the road

For roads, OSM values should be maintained according to the `highway` self-labeled classification, not sorted as risk severity without basis. OSM is not an official government standard, but it does form the semantic structure of the data source.

The proposed classification of CRP:

| Title         | The corresponding labels                       |
| ------------- | -------------------------------------- |
| No road     | Zero or no symptoms.                |
| Light track      | `path`, `footway`, `cycleway`, `track` |
| the Service Way    | `service`                              |
| The Local Way      | `residential`, `unclassified`          |
| The Collector's Way | `tertiary`                             |
| The Main Way      | `secondary`, `primary`                 |
| the Highway Highway       | `trunk`, `motorway`                    |

For flight analysis, this classification should be stored as a “land type”, not a “road hazard.”

## 8. Building condition and height of artificial barrier

The FAA considers a structure higher than 499 feet, approximately 152 meters, above ground level as an aeronautical study obstruction. Also structures less than 200 feet, approximately 61 meters, may require marking or evaluation, depending on the location. ([Federal Aviation Administration][10])

For the Light Aviation CRP:

| Title                   | Barrier height above ground |
| ----------------------- | -------------------------: |
| Short barrier              |                 (0<H<15,m) |
| Moderate barrier              |            (15\leq H<30,m) |
| The High Barrier               |            (30\leq H<61,m) |
| Significant aviation barrier |           (61\leq H<152,m) |
| Very high barrier         |               (H\geq152,m) |

The 61 and 152 meter boundaries are taken from the FAA framework. The 15 and 30 meter boundaries are operational divisions of the project and should be introduced as such.

More importantly, the official detection of the aviation barrier is not just based on the absolute height of the structure; the distance from the airport, the flight paths and the levels of Part 77 are also important. Therefore, the `aeronautical_obstruction` tag should not be determined by this table alone.

## 9. Natural and artificial barriers

For natural and artificial barriers, there is no formal standard for converting all types of complications into a numerical order of risk.

### Type of complication

| Code code | Title                  |
| -: | ---------------------- |
|  0 | Uncomplicated is registered.     |
|  1 | Water or wetland            |
|  2 | Tree or forest cover.    |
|  3 | Shrub               |
|  4 | Nude stone or rockfall |
|  5 | The Abyss                 |
|  6 | The Building                |
|  7 | Tower, mast or chimney      |
|  8 | Arrow or Power Transmission Line  |

### Intensity of effect on flight

The intensity of the effect should be calculated based on the actual height, horizontal distance, necessary clearance and information of the bird’s vehicle; not simply the type of barrier. Therefore:

[
R_{\mathrm{obstacle}}
=====================

f(H_{\mathrm{obstacle}},D_{\mathrm{horizontal}},
h_{\mathrm{UAV}},r_{\mathrm{safe}})
]

The title “critical barrier” is not enough without these calculations.

## 10. Classification of time

The previous division of the clock into four six-hour windows was a processing choice, not the night and day standard. The scientific definition of night and day should be based on the position of the sun.

A more standard classification:

| Title           | Definition                                    |
| --------------- | ---------------------------------------- |
| Day of Day             | The height of the Sun's center above the horizon.         |
| Twilight Civil   | Sun elevation between (0^\circ) and (-6^\circ) |
| Sea Twilight | Between (-6^\circ) and (-12^\circ)             |
| Astrological Twilight  | Between (-12^\circ) and (-18^\circ)            |
| Night              | Sun elevation less than (-18^\circ)        |

However, since the current code has only four fixed UTC windows, their proper designation is:

```text
UTC_00_06
UTC_06_12
UTC_12_18
UTC_18_24
```

Not all of them should be definitively referred to as "day" or "night" because day and night change with season and coordinates. For example, part of the range 00 to 06 UTC in Boulder can be either evening or night depending on the season.

## 11. Critical Level

Previous Frontier Risk Score:

```text
Normal: Less than 2
Caution: 2 Up to less than 4
Up top: 4 Up to less than 6
Critical crisis: At least at least 6
```

It was not an official standard, as its weights were set by the project. WMO, FAO and FAA standards do not provide a common unit for combining temperature, RH, wind, slope, altitude and obstacles.

So the correct name of this variable is:

```text
Project CRP composite risk score
```

And no:

```text
standard hazard level
```

Suggest rewrite:

| Title             | Definition                                                      |
| ----------------- | ---------------------------------------------------------- |
| Level 0 – No Flag | No standard or operating thresholds have been breached               |
| Level 1 – Attention      | A sub threshold has been breached                                 |
| Level 2 – Alert     | One main threshold or at least two sub thresholds have been breached         |
| Level 3 – Critical    | Mission Stop Thresholds or several major Thresholds have been breached at the same time |

The main thresholds should be derived from the actual characteristics of the drone, such as maximum allowable wind, minimum clearance, maximum acceptable trajectory slope, and battery temperature range. Without device specifications, the standard and general critical level cannot be defined.



[1]: https://community.wmo.int/site/knowledge-hub/programmes-and-initiatives/instruments-and-methods-of-observation-programme-imop/guide-instruments-and-methods-of-observation-wmo-no-8-0?utm_source=chatgpt.com "Guide to Instruments and Methods of Observation (WMO-No. 8)"
[2]: https://etrp.wmo.int/pluginfile.php/47030/mod_resource/content/6/climpact_indices_table_updated18Aug2023.pdf?utm_source=chatgpt.com "Summary of Climpact Climate Indices"
[3]: https://www.climdex.org/learn/indices/sector/?utm_source=chatgpt.com "Indices | Climdex"
[4]: https://www.weather.gov/arx/why_dewpoint_vs_humidity?utm_source=chatgpt.com "Dew Point vs Humidity"
[5]: https://weather.metoffice.gov.uk/guides/coast-and-sea/beaufort-scale?utm_source=chatgpt.com "Beaufort wind force scale - Met Office"
[6]: https://www.fao.org/4/t0165e/t0165e07.htm?utm_source=chatgpt.com "https://www.fao.org/4/t0165e/t0165e07.htm"
[7]: https://www.fao.org/4/X0596E/X0596e02.htm?utm_source=chatgpt.com "LAND COVER CLASSIFICATION SYSTEM"
[8]: https://www.fao.org/mountain-partnership/about/vision-and-mission/en?utm_source=chatgpt.com "Vision and mission | Mountain Partnership"
[9]: https://www.fao.org/fileadmin/user_upload/mountain_partnership/docs/thesis%20Adrian%20Ward.pdf?utm_source=chatgpt.com "Thesis Title: Subtitle"
[10]: https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_70_7460-1L.pdf?utm_source=chatgpt.com "AC 70/7460-IL"
[11]: https://www.weather.gov/media/gsp/fire/NC13/pfw_0211.pdf?utm_source=chatgpt.com "Fire Weather"



