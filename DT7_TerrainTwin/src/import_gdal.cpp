#include <gdal_priv.h>
#include <ogr_spatialref.h>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <vector>
#include <cmath>
#include <memory>
int main(int argc,char**argv){if(argc!=4){std::cerr<<"terrain_import input.tif band output.grid (projected north-up metres only; datum not inferred)\n";return 2;}GDALAllRegister();std::unique_ptr<GDALDataset,decltype(&GDALClose)> d(static_cast<GDALDataset*>(GDALOpen(argv[1],GA_ReadOnly)),GDALClose);if(!d)return 2;auto sr=d->GetSpatialRef();double gt[6];if(!sr||!sr->IsProjected()||std::abs(sr->GetLinearUnits()-1)>1e-9||d->GetGeoTransform(gt)!=CE_None||gt[1]<=0||gt[5]>=0||gt[2]!=0||gt[4]!=0){std::cerr<<"CRS/grid not supported; use explicit external reprojection\n";return 2;}int b=std::atoi(argv[2]),nx=d->GetRasterXSize(),ny=d->GetRasterYSize();if(b<1||b>d->GetRasterCount()||nx<2||ny<2||1LL*nx*ny>4000000)return 2;auto band=d->GetRasterBand(b);int ndok=0,scaleok=0,offok=0;double nd=band->GetNoDataValue(&ndok),scale=band->GetScale(&scaleok),offset=band->GetOffset(&offok);if(!scaleok)scale=1;if(!offok)offset=0;std::ofstream o(argv[3]);o<<std::setprecision(17)<<nx<<' '<<ny<<' '<<gt[0]+gt[1]/2<<' '<<gt[3]+gt[5]*(ny-.5)<<' '<<gt[1]<<' '<<-gt[5]<<'\n';std::vector<double> row(nx);std::vector<unsigned char> mask(nx);for(int j=ny-1;j>=0;j--){if(band->RasterIO(GF_Read,0,j,nx,1,row.data(),nx,1,GDT_Float64,0,0)!=CE_None||band->GetMaskBand()->RasterIO(GF_Read,0,j,nx,1,mask.data(),nx,1,GDT_Byte,0,0)!=CE_None)return 2;for(int i=0;i<nx;i++){if(!mask[i]||!std::isfinite(row[i])||(ndok&&row[i]==nd))o<<"null ";else o<<row[i]*scale+offset<<' ';}o<<'\n';}std::cerr<<"Horizontal CRS: "<<sr->GetName()<<"; vertical datum requires independent metadata.\n";return o?0:2;}
