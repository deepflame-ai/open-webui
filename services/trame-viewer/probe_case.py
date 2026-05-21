import os, sys
from vtkmodules.vtkIOGeometry import vtkOpenFOAMReader
from vtkmodules.vtkCommonDataModel import vtkMultiBlockDataSet, vtkDataSet

case = sys.argv[1]
foam = next((os.path.join(case, f) for f in os.listdir(case) if f.endswith('.foam')), None)
if foam is None:
    foam = os.path.join(case, os.path.basename(case)+'.foam')
    open(foam, 'a').close()
print('foam', foam)
r = vtkOpenFOAMReader()
r.SetFileName(foam)
r.SetCreateCellToPoint(1)
r.EnableAllCellArrays()
r.EnableAllPointArrays()
r.UpdateInformation()
print('times', [r.GetTimeValues().GetValue(i) for i in range(r.GetTimeValues().GetNumberOfTuples())] if r.GetTimeValues() else None)
# print arrays
sel = r.GetCellDataArraySelection()
print('cell arrays', [sel.GetArrayName(i) for i in range(sel.GetNumberOfArrays())][:50])
psel = r.GetPointDataArraySelection()
print('point arrays', [psel.GetArrayName(i) for i in range(psel.GetNumberOfArrays())][:50])
r.Update()
out = r.GetOutputDataObject(0)
print('output', type(out), out.GetClassName(), 'blocks' if hasattr(out, 'GetNumberOfBlocks') else '')

def walk(obj, path=''):
    if obj is None: return
    if obj.IsA('vtkMultiBlockDataSet'):
        for i in range(obj.GetNumberOfBlocks()):
            walk(obj.GetBlock(i), f'{path}/{i}')
    elif obj.IsA('vtkDataSet'):
        print(path, obj.GetClassName(), obj.GetNumberOfPoints(), obj.GetNumberOfCells())
        pd=obj.GetPointData(); cd=obj.GetCellData()
        print('  pd', [pd.GetArrayName(i) for i in range(pd.GetNumberOfArrays())][:20])
        print('  cd', [cd.GetArrayName(i) for i in range(cd.GetNumberOfArrays())][:20])
walk(out)
