#  (C) Copyright 2010-2020 Enthought, Inc., Austin, TX
#  All rights reserved.

import numpy as np

from mayavi.tools.mlab_scene_model import MlabSceneModel
from mayavi.core.ui.mayavi_scene import MayaviScene
from traits.api import Array, Instance, Int, on_trait_change
from traitsui.api import View, Item
from tvtk.pyface.scene_editor import SceneEditor

from force_wfmanager.ui.review.base_data_view import BaseDataView


class MDTrajView(BaseDataView):

    #: Trajectory of particle coordinates in format
    #: [timestep, particle, (x, y, z)]
    traj = Array

    #: Dimensions of simulation cell
    dim = Array

    #: Vector corresponding to color values for each particle
    color = Array

    #: Timestep of trajectory to display
    timestep = Int

    #: Mayavi Scene model object to be displayed
    _scene_model = Instance(MlabSceneModel)

    def default_traits_view(self):
        return View(
            Item(
                name='_scene',
                editor=SceneEditor(scene_class=MayaviScene),
                show_label=False,
                resizable=True,
                height=500,
                width=500
            ),
            resizable=True
        )

    def __scene_model_default(self):
        return self._create_scene_model()

    def _create_scene_model(self):
        model = MlabSceneModel()
        if self.traj.size > 0:
            x = self.traj[self.timestep, ..., 0]
            y = self.traj[self.timestep, ..., 1]
            z = self.traj[self.timestep, ..., 2]
            if self.color.size > 0:
                s = self.color
            else:
                s = np.zeros(x.size)
            model.mlab.points3d(
                x, y, z, s,
                mode='sphere',
                scale_mode='none',
                transparent=False
            )
        return model

    def _update_scene(self):
        if (
                self.analysis_model.is_empty
                or self.analysis_model.selected_step_indices is None
        ):
            self.traj = np.array([])
            self.dim = np.array([])
            self.color = np.array([])

        else:
            index = self.analysis_model.selected_step_indices[0]
            self.timestep = index
            data = self.analysis_model.step_metadata[index]
            try:
                self.traj = data['md_traj']['traj']
                self.dim = data['md_traj']['dim']
                self.color = data['md_traj']['color']
            except KeyError:
                self.traj = np.array([])
                self.dim = np.array([])
                self.color = np.array([])

    @on_trait_change("analysis_model:step_metadata[],"
                     "analysis_model.selected_step_indices")
    def request_update(self):
        # Listens to the change in data points in the analysis model.
        # Enables the plot update at the next cycle.
        self.update_required = True

    def update_data_view(self):
        """Recreates Mayavi Scene each time an update is prompted"""
        self._update_scene()
        self._scene_model = self._create_scene_model()
