try:
    from vtkmodules.vtkIOGeometry import vtkOpenFOAMReader
    print('vtkOpenFOAMReader: vtkIOGeometry')
except Exception as e:
    print('no vtkIOGeometry', e)
try:
    from vtkmodules.vtkIOParallel import vtkPOpenFOAMReader
    print('vtkPOpenFOAMReader: vtkIOParallel')
except Exception as e:
    print('no vtkIOParallel', e)
