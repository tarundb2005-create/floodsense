import ee
ee.Initialize(project="floodsense-518212")
print(ee.String("Hello from the Earth Engine servers!").getInfo())