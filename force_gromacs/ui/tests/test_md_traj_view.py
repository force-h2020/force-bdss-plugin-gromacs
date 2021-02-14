#  (C) Copyright 2010-2020 Enthought, Inc., Austin, TX
#  All rights reserved.

from unittest import TestCase

import numpy as np

from mayavi.tools.mlab_scene_model import MlabSceneModel

from force_wfmanager.model.analysis_model import AnalysisModel
from force_gromacs.ui.md_traj_viewer import MDTrajView


class TestMDTrajView(TestCase):

    def assertArrayEqual(self, array_1, array_2, tol=1E-5):
        self.assertTrue(np.allclose(array_1, array_2, rtol=tol))

    def setUp(self):
        self.traj = np.array([
            [[2.741, 7.518, 3.306], [3.075, 7.604, 3.104],
             [3.410, 7.690, 2.901], [3.744, 7.775, 2.699],
             [2.516, 0.583, 1.985], [2.551, 0.953, 2.135],
             [2.586, 1.322, 2.285], [2.621, 1.691, 2.435],
             [6.715, 2.014, 3.789], [6.999, 1.741, 3.721],
             [7.283, 1.467, 3.654], [7.567, 1.194, 3.587]]])
        self.dim = np.array([10, 10, 10])
        self.color = np.array([1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3])
        self.analysis_model = AnalysisModel(
            header=['parameter_1', 'parameter_2',
                    'kpi_1'],
            _evaluation_steps=[('A', 1.45, 10),
                               ('A', 5.11, 12),
                               ('B', 4.999, 17),
                               ('B', 4.998, 22)],
            _step_metadata=[
                {
                    'md_traj': {
                        'traj': self.traj,
                        'dim': self.dim,
                        'color': self.color
                    },
                }, {}, {}, {}
            ]
        )
        self.view = MDTrajView(
            analysis_model=self.analysis_model
        )

    def test_init(self):
        self.assertEqual(0, self.view.traj.size)
        self.assertEqual(0, self.view.dim.size)
        self.assertEqual(0, self.view.color.size)

    def test_create_scene_model(self):
        self.analysis_model.selected_step_indices = [0]
        self.view.update_data_view()

        model = self.view._create_scene_model()

        self.assertIsInstance(model, MlabSceneModel)
        self.assertArrayEqual(self.traj, self.view.traj)
        self.assertArrayEqual(self.dim, self.view.dim)
        self.assertArrayEqual(self.color, self.view.color)
