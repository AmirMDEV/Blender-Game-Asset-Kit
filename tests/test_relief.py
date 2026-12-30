"""Offline checks for extracted material maps, measured candidates and triage payloads."""
import json
import unittest
from pathlib import Path
import numpy as np
from tools import frontpage
from tools.relief import allocate_patches,chart_positions,locate,lod
from portable.audit_brief import brief

ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'docs/relief'


def read(path):
    return json.loads(path.read_bytes())


class ReliefTests(unittest.TestCase):
    def test_tiled_uv_space(self):
        patch=dict(size=np.array([.1,.52]),arc=np.linspace(0,.52,9))
        mask=np.zeros((128,128),np.uint8)
        mask[60:70]=1
        self.assertTrue(allocate_patches([patch],128,mask,100))
        self.assertGreater(len(patch['tiles']),1)
        for tile in patch['tiles']:
            tri=np.array([[[0,tile['begin']],[.1,tile['begin']],[.1,tile['end']]]])
            uv=chart_positions(patch,tri)
            self.assertTrue(uv.max()<128 and uv.min()>0)
            self.assertTrue(uv[:,:,1].max()<60 or uv[:,:,1].min()>70)

    def test_regular_rings_only(self):
        rows,cols=36,16
        v=[]
        f=[]
        for ring in range(rows):
            for col in range(cols):
                angle=(col+.25)*np.pi*2/cols
                r=.01+.00014*(ring%2)
                v.append([ring*.002,r*np.cos(angle),r*np.sin(angle)])
                if ring==0:continue
                a=(ring-1)*cols+col
                b=(ring-1)*cols+(col+1)%cols
                f.extend([[a,b,b+cols],[a,b+cols,a+cols]])
        for i in range(1,cols-1):
            f.append([0,i+1,i])
            f.append([(rows-1)*cols+k for k in (0,i,i+1)])
        ring,=locate(np.array(v),np.array(f))
        p,n,t,_=lod(ring,.1)
        self.assertLess(len(p),len(f))
        self.assertTrue(np.allclose(np.linalg.norm(n,axis=2),1.))
        self.assertTrue(np.allclose((n*t[:,:,:3]).sum(2),0.))
        self.assertTrue((t[:,:,3]==1).all())
        self.assertFalse(list(locate(np.asarray(v),np.asarray(f[:-1]))))

    def test_material_coverage(self):
        data=frontpage.read('docs/inspect/index.js')
        extra=frontpage.read('docs/inspect/optimized.js')
        for key,items in data.items():
            for i,row in list(enumerate(items))+([(3,extra[key])] if key in extra else []):
                folder=ROOT/'docs/inspect'/key
                script=folder/f'{i}-pbr.js'
                self.assertEqual(script.exists(),'file' in row)
                if not script.exists():continue
                p=json.loads(script.read_text('utf8').split('(',1)[1][:-2])
                self.assertEqual((p['id'],p['level']),(key,i))
                self.assertTrue(p['orm'])
                self.assertEqual(bool(p['normal'] and p['tangent']),row['hasNormal'])
                for label in ['normal','roughness','metallic']:
                    self.assertEqual((folder/f'{i}-{label}.webp').is_file(),label!='normal' or row['hasNormal'])

    def test_signed_results(self):
        extra=frontpage.read('docs/inspect/optimized.js')
        curved={'sol-08':7,'sol-12':11,'luna-02':5}
        self.assertEqual(set(extra),{'relay-03','morrow','luna-05',*curved})
        for key,row in extra.items():
            folder=PROOF/key
            decision=read(folder/'decision.json')
            result=read(folder/('trial-'+str(len(decision['trials']))+'.json'))
            bake=read(folder/'bake.json')
            self.assertTrue(result['passed'])
            self.assertEqual(row['sha256'],decision['sha256'])
            self.assertEqual(row['sha256'],result['sha256']['optimized'])
            if key not in curved or key=='sol-12':
                gpu=read(folder/'gpu.json')
                self.assertTrue(gpu['browser']['verified'])
                self.assertEqual(row['sha256'],gpu['inputSHA256'])
            self.assertEqual(read(folder/'before-uv.json')['sha256'],result['sha256']['original'])
            self.assertEqual(row['audit']['errors'],[])
            self.assertEqual((row['audit']['hard'],row['audit']['overlap'],row['collapsed']),(0,0,0))
            for field in ['triangles','bytes']:
                self.assertLess(bake['reduced'][field],bake['source'][field])
            self.assertEqual(len(result['views']),curved.get(key,5))
            if key in curved:
                calibration=read(folder/'calibration.json')
                self.assertEqual(calibration['sha256']['original'],decision['source'])
                self.assertTrue(calibration['calibration'] and calibration['passed'])
                self.assertEqual([v['camera'] for v in result['views']],
                                 [v['camera'] for v in calibration['views']])
                self.assertEqual(bake['transfer']['missingSamples'],0)
                self.assertTrue(bake['surfaces'])
                for i,p in enumerate(bake['surfaces']):
                    self.assertEqual(p['kind'],'curved')
                    self.assertLessEqual(p['deviationPx'],.5)
                    close=[v for v in result['views'] if v['camera'].get('patch')==i]
                    self.assertEqual(len(close),2)
                    self.assertTrue(all(v['passed'] for v in close))
                    self.assertTrue(any(v['original_vs_optimized']['ssim']>v['original_vs_flat']['ssim']
                                        for v in close))
                continue
            if key=='luna-05':
                calibration=read(folder/'calibration.json')
                self.assertTrue(calibration['calibration'] and calibration['passed'])
                self.assertEqual(calibration['sha256']['original'],decision['source'])
                self.assertEqual(len(bake['surfaces']),1)
                self.assertEqual(bake['transfer']['missingSamples'],0)
                close=[v for v in result['views'] if v['camera']['kind']=='macro']
                self.assertEqual(len(close),2)
                for view in close:
                    self.assertGreater(view['original_vs_optimized']['ssim'],view['original_vs_flat']['ssim'])
                continue
            confirmation=read(folder/'automatic.json')
            self.assertEqual(confirmation['sha256'],result['sha256'])
            self.assertTrue(confirmation['passed'])
            self.assertEqual(len(confirmation['views']),4 if key=='relay-03' else 5)
            for view in result['views']:
                self.assertTrue(view['passed'])
                self.assertGreater(view['original_vs_optimized']['ssim'],view['original_vs_flat']['ssim'])

    def test_qa_input(self):
        records=read(PROOF/'UV-reports.json')
        counts=read(PROOF/'Tokens.json')
        self.assertEqual(sum(len(x) for x in records.values()),counts['reports'])
        self.assertEqual(counts['full']-counts['brief'],counts['saved'])
        self.assertIn(f"{counts['full']:,} → {counts['brief']:,}",frontpage.page())
        for job,levels in records.items():
            result=brief(levels)
            for report,row in zip(levels,result['levels'],strict=True):
                d=dict(zip(result['fields'],row,strict=True))
                for key in ['sha256','verdict','errors','review']:self.assertEqual(d[key],report[key])
                self.assertEqual(d['overlapPairs'],report['uv']['overlap']['positiveAreaPairs'])

    def test_map_opt_out(self):
        record=read(PROOF/'normal-policy.json')
        self.assertEqual(record['on']['master'],record['off']['master'])
        for setting in ['on','off']:
            self.assertFalse(record[setting]['failures'])
            self.assertEqual(len(record[setting]['levels']),3)
            for level in record[setting]['levels']:
                self.assertEqual('Normal' in level['channels'],setting=='on')
                self.assertIn('MetalRough',level['channels'])
