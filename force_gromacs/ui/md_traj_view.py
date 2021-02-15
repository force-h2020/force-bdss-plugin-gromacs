#  (C) Copyright 2010-2020 Enthought, Inc., Austin, TX
#  All rights reserved.

import numpy as np

from mayavi.core.api import PipelineBase
from mayavi.tools.mlab_scene_model import MlabSceneModel
from mayavi.core.ui.mayavi_scene import MayaviScene
from traits.api import (
    Array, Instance, Int, on_trait_change, Str, Dict,
    Property, List
)
from traitsui.api import View, Item, RangeEditor, UItem
from tvtk.pyface.scene_editor import SceneEditor

from force_bdss.api import MCORuntimeEvent, UIEventMixin
from force_wfmanager.ui.review.base_data_view import BaseDataView


class MDTrajEvent(MCORuntimeEvent, UIEventMixin):
    """Braodcasts trajectory data from an MD simulation that can be
    stored as metadata for each MCO run
    """

    #: Nested lists containing trajectory of particle coordinates
    #: with shape (n_timestep, n_particle, 3)
    traj = List

    #: Dimensions of simulation cell with shape (n_timestep, 3)
    dimensions = List

    #: Vector corresponding to color values for each particle
    #: (n_timestep, n_particle)
    colors = List

    def serialize(self):
        return {
            'md_traj': {
                'traj': self.traj,
                'dimensions': self.dimensions,
                'colors': self.colors,
            }
        }


class MDTrajView(BaseDataView):
    """Displays trajectory data from an MD simulation that has be
    stored as metadata for each MCO run
    """

    #: Short description for the UI selection (to be overwritten)
    description = "Gromacs Trajectory Viewer"

    #: Trajectory of particle coordinates with shape
    #: (n_timestep, n_particle, 3)
    traj = Array

    #: Dimensions of simulation cell with shape (n_timestep, 3)
    dimensions = Array

    #: Vector corresponding to color values for each particle
    #: (n_timestep, n_particle)
    colors = Array

    #: Timestep of trajectory to display
    timestep = Int(0)

    #: Mayavi Scene model object to be displayed
    scene = Instance(MlabSceneModel)

    #: Mayavi Pipeline to handle displaying timeseries of
    #: coordinates
    plot = Instance(PipelineBase)

    #: Property to return the number of timesteps in the traj
    _n_timesteps = Property(Int, depends_on='traj')

    def default_traits_view(self):
        return View(
            Item(
                name='scene',
                editor=SceneEditor(scene_class=MayaviScene),
                show_label=False,
                resizable=True,
                height=500,
                width=500,
            ),
            UItem(
                'timestep',
                editor=RangeEditor(
                    low=0,
                    high_name='_n_timesteps'
                ),
                visible_when='_n_timesteps > 0'
            ),
            resizable=True
        )

    def _scene_default(self):
        return MlabSceneModel()

    def _get__n_timesteps(self):
        """Number of timesteps that can be selected in slider"""
        if self.traj.size == 0:
            return 0
        return len(self.traj) - 1

    @on_trait_change('timestep')
    def _update_scene_model(self, reset=False):
        """Updates the state of the MlabSceneModel upon selection
        of a new timestep.

        Parameters
        ----------
        reset: bool, optional
            Whether or not to reset the scene's variables when
            updating - this must occur if the number of particles
            in the trajectory may change
        """

        if self.traj.size == 0:
            return

        x = self.traj[self.timestep, ..., 0]
        y = self.traj[self.timestep, ..., 1]
        z = self.traj[self.timestep, ..., 2]

        if self.colors.size:
            s = self.colors[self.timestep]
        else:
            s = None

        # Create a new Mayavi scene and pipeline if not been set
        # up yet. Else, simply update the existing objects
        if self.plot is None:
            args = (x, y, z)
            kwargs = {
                'mode': 'sphere',
                'scale_mode': 'none',
                'transparent': False
            }
            if s is not None:
                args = *args, s
            self.plot = self.scene.mlab.points3d(
                *args, **kwargs,
                figure=self.scene.mayavi_scene
            )
        else:
            kwargs = {
                'x': x,
                'y': y,
                'z': z
            }
            if s is not None:
                kwargs['scalars'] = s
            if reset:
                self.plot.mlab_source.reset(**kwargs)
            else:
                self.plot.mlab_source.trait_set(**kwargs)

    def _update_scene(self):
        """Updates the Mayavi Scene upon a change in trajectory
        data set that is being displayed
        """
        traj = []
        dimensions = []
        colors = []
        if (
                self.analysis_model.is_empty
                or self.analysis_model.selected_step_indices is None
        ):
            pass
        else:
            index = self.analysis_model.selected_step_indices[0]
            data = self.analysis_model.step_metadata[index]
            try:
                traj = data['md_traj']['traj']
                dimensions = data['md_traj']['dimensions']
                colors = data['md_traj']['colors']
            except KeyError:
                traj = []
                dimensions = []
                colors = []

        self.traj = np.array(traj)
        self.dimensions = np.array(dimensions)
        self.colors = np.array(colors)

    @on_trait_change("analysis_model:step_metadata[],"
                     "analysis_model.selected_step_indices")
    def request_update(self):
        # Listens to the change in data points in the analysis model.
        # Enables the plot update at the next cycle.
        self.update_required = True

    def update_data_view(self):
        """Recreates Mayavi Scene each time an update is prompted"""
        self.timestep = 0
        self._update_scene()
        self._update_scene_model(reset=True)
