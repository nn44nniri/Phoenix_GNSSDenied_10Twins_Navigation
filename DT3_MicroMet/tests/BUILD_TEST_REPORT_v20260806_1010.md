# BUILD TEST REPORT — climate_twin_v20260806_1010

## The issue is reported.
In the actual DEM, the 3D report might have revealed these problems:

1. The Latitude axis is virtually bound to a line or a sample;
2. DEM level is not clear in the background;
3. The absolute height of the MSL area, such as 1500 up to more than 2000 meters, compresses and finesses the unevenness and climatic layer of 100 meters AGL.

## Causes
- Converting the coordinates of the center of the pixels independently did not create a suitable geographic grid for Plotly for some of the images.
- The `aspectmode=data` mode compared the degree of longitude/latitude directly to the height meter.
- The Z-axis was plotted based on the absolute height of the MSL, while the difference in elevations in the area was required to be seen for local representation.
- The translucent climatological surface without adequate lighting and contour would have obscured the underlying DEM detail.

## Reformation

### 1. Correct 2D network Longitude and Latitude
- The entire GeoTIFF expanse becomes WGS84.
- The DEM is resampled by `rasterio.warp.reproject` over a two-dimensional regular network.
- Longitude and latitude are built with `numpy.meshgrid`.
- The number of independent lengths and widths is checked and the single-line grid is rejected with clear error.

### 2. Correct DEM reading
- CRS, NoData, scale and offset band height are checked.
- Infinite values and invalid sentinels are masked.
- Bilinear resampling is performed to maintain an uneven shape.

### 3. local height axis
The actual MSL values have not changed and are displayed in hover, but the plot axis starts at the minimum DEM of the region:

```text
z_display = z_MSL - min(z_DEM_MSL)
```

To apply for 100 AGL meter:

```text
z_climate_display = z_DEM_MSL + 100 - min(z_DEM_MSL)
```

In this way the absolute height over 2000 meter no longer chops the chart. The Z axis title is now `Height above DEM minimum (m)`.

### 4. Readability of DEM
- the Earth Color for the Earth
- Lighting and shadow;
- the height contours;
- climate level with less default transparency;
- Manual aspect ratio based on the actual width and length of the area in meters;
- Local Plotly file to run offline.

## 1 Exam: Geographic DEM
- CRS: EPSG:4326
- Display Network: 80×80
- Independent lengths: 80
- Independent widths: 80
- DEM Height: About 90 to 150 msL
- Climatic level: 100 meter AGL
- Result: Successful

## 2 Exam: Dem pictured similar to Boulder
- CRS: EPSG:32613
- Main Dimensions: 220×160
- Display Network: 120×87
- Independent lengths: 120
- Independent widths: 87
- DEM Height: About 1531 to 2019 msL
- Climatic level: 100 meter AGL
- Result: Successful

Despite the height of the MSL over 2000 meters, the plot axis is local and the view span only covers the unevenness of the area plus the requested height.

## Essential Reports Files
These four files should stay together:

```text
micromet_3d_dem_agl_100m.html
micromet_3d_dem_agl_100m_data.js
micromet_3d_dem_agl_100m_manifest.json
plotly-2.35.2.min.js
```
