#%%

# https://podaac.jpl.nasa.gov/cloud-datasets?view=list&ids=Keywords&values=Terrestrial%20Hydrosphere
# https://podaac.github.io/tutorials/quarto_text/SWOT.html#swot-data-resources-tutorials
# https://podaac.jpl.nasa.gov/dataset/SWOT_L2_HR_Raster_2.0
# https://podaac.github.io/tutorials/notebooks/datasets/SWOTHR_localmachine.html
# https://code.earthengine.google.com/cd001368cb11996c81c04af5a355d080

import earthaccess
import xarray as xr
import hvplot.xarray
import matplotlib.pyplot as plt

#%%
raster_results = earthaccess.search_data(short_name = 'SWOT_L2_HR_Raster_2.0', 
                                        temporal = ('2024-06-01 00:00:00', '2024-06-01 23:59:59'), # can also specify by time
                                        granule_name = '*100m*', # here we filter by files with '100m' in the name (This collection has two resolution options: 100m & 250m)
                                        bounding_box = (-74.6941, 8.6793, -74.4084, 8.9181)) # Lake Travis near Austin, TX


#%%

# ds_raster = xr.open_mfdataset(earthaccess.open([raster_results[0]]), engine='h5netcdf')
# ds_raster

# auth = earthaccess.login()
earthaccess.download([raster_results[0]], "./data_downloads")

#%%
ds_raster = xr.open_mfdataset(f'data_downloads/SWOT_L2_HR_Raster_250m_UTM49R_N_x_x_x_017_284_052F_20240629T043135_20240629T043156_PIC0_01*', engine='h5netcdf')
ds_raster

#%%
ds_raster.wse.hvplot.image(y='y', x='x')


#%%

ds_raster.water_frac.hvplot.image(y='y', x='x').opts(clim=(0, 1))

#%%

ds_raster.water_frac_uncert.hvplot.image(y='y', x='x').opts(cmap='jet', clim=(0, 4))

#%%

import rioxarray
import xarray as xr

ds = ds_raster
crs = "EPSG:32649"

bandList = list(ds.data_vars)[3:15]
# Select variables and stack them along a new dimension
stacked_ds = xr.concat([ds[var_name] for var_name in bandList], dim='band')

# Assign band names (optional)
stacked_ds = stacked_ds.assign_coords(band=bandList)

# Ensure the dataset has spatial dimensions and CRS
stacked_ds.rio.write_crs(crs, inplace=True)

# Export the stacked dataset to a GeoTIFF file
stacked_ds.rio.to_raster('outputs/hunan_floods_swot_lzw.tif', driver="GTiff", compress="LZW")

