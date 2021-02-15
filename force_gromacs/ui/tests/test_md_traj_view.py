#  (C) Copyright 2010-2020 Enthought, Inc., Austin, TX
#  All rights reserved.

from unittest import TestCase

import numpy as np

from mayavi.tools.mlab_scene_model import MlabSceneModel

from force_wfmanager.model.analysis_model import AnalysisModel
from force_gromacs.ui.md_traj_view import MDTrajView


class TestMDTrajView(TestCase):

    def assertArrayEqual(self, array_1, array_2, tol=1E-5):
        self.assertTrue(np.allclose(array_1, array_2, rtol=tol))

    def setUp(self):
        self.traj = np.array([
            [[2.741, 7.518, 3.306], [3.075, 7.604, 3.104],
             [3.410, 7.690, 2.901], [3.744, 7.775, 2.699]],
            [[2.541, 7.518, 3.306], [3.475, 7.604, 3.104],
             [3.310, 7.690, 2.901], [3.344, 7.775, 2.699]]
        ])
        self.dimensions = np.array([[10, 10, 10], [10, 10, 10]])
        self.colors = np.array([[1, 1, 1, 1], [1, 2, 3, 4]])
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
                        'dimensions': self.dimensions,
                        'colors': self.colors
                    },
                },
                {
                    'md_traj': {
                        'traj': self.traj,
                        'dimensions': self.dimensions,
                        'colors': []
                    },
                }, {}, {}
            ]
        )
        self.view = MDTrajView(
            analysis_model=self.analysis_model
        )

    def test_init(self):
        self.assertEqual(0, self.view.traj.size)
        self.assertEqual(0, self.view.dimensions.size)
        self.assertEqual(0, self.view.colors.size)
        self.assertEqual(0, self.view._n_timesteps)
        self.assertEqual(0, self.view.timestep)

    def test_create_scene_model(self):
        self.analysis_model.selected_step_indices = [0]
        self.view.update_data_view()

        self.assertArrayEqual(self.traj, self.view.traj)
        self.assertArrayEqual(self.dimensions, self.view.dimensions)
        self.assertArrayEqual(self.colors, self.view.colors)
        self.assertEqual(1, self.view._n_timesteps)
        self.assertEqual(0, self.view.timestep)
