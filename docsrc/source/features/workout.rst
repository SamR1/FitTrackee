Workout
#######

Creation
********

A workout can be created by:

- uploading manually a file or a zip archive containing a limited number of files,
- or entering workout data (without file).

.. note::
  | For now, **FitTrackee** has no importer, but some `third-party tools <../third_party_tools.html#importers>`__ allow you to import workouts (for instance from Garmin or Strava accounts).

File upload
===========

.. versionchanged:: 0.10.0  support for .fit, .kml/.kmz and .tcx files, asynchronous uploads for larger files
.. versionchanged:: 0.10.3  pause events triggering segment creation (.fit files only)
.. versionchanged:: 1.3.0  added possibility to add photos and a preview button for markdown

Supported files extensions are:

- .gpx
- .fit
- .kml and .kmz

  - versions supported: 2.2.0 and 2.3.0
  - only files with ``Placemark``/``MultiTrack``/``Tracks`` are supported.
  - files with folders, multiple ``Placemark`` or photos in kmz archives are not supported for now.

- .tcx
- .zip archive containing files with one of the supported extensions

The maximum file size and number can be modified by administrators.

.. warning::

   Only files containing at least time and coordinates are supported (otherwise, errors may occur on upload).


.. figure:: ../_images/workout-creation-with-file.png
   :alt: Form for file upload

   Form for file upload

.. admonition:: Technical notes

  For extensions other than .gpx, files are converted to .gpx:

  - | .fit: generated .gpx file contains one track (``<trk>``). Depending on user preferences, a new segment (``<trkseg>``) can be created after pause events:
    |  - all pause events,
    |  - only manual pause event.
    | Pause events are ignored in case of `multi-activities sports <workout.html#multi-activities-sports>`__.
  - .kml: generated .gpx file contains one track (``<trk>``) corresponding to ``<MultiTrack>``, containing one segment (``<trkseg>``) per kml track (``<Track>``)
  - .tcx: generated .gpx file contains one track (``<trk>``) containing one segment (``<trkseg>``) per activity (``<Activity>``)

Archive files (.zip) upload can be asynchronous when enabled by the administrators.
Asynchronous uploads can be displayed in user account and can be interrupted by the user.
In case errors are encountered, the list of error files is displayed at the end of the upload.


.. note::
  Weather data are not collected during asynchronous uploads to avoid hitting API rate limit.

.. warning::
  | A timeout is set to prevent long-running uploads.
  | Errored or aborted uploads are not reprocessed.

A notification is displayed after task completion.

Data entry
==========

.. versionchanged:: 0.7.10 add ascent and descent
.. versionchanged:: 1.1.2 added total calories to workout without file, elevation related inputs disabled for workout for sports without elevation
.. versionchanged:: 1.3.0  added possibility to add photos and a preview button for markdown

Users can create a workout without file by entering date, time, duration, distance, ascent, descent and calories.

.. figure:: ../_images/workout-creation-without-file.png
   :alt: Form for workout creation without a file


Sports
======

30 sports are available.

| Most icons for sports are made by `Freepik <https://www.freepik.com/>`__ from `Flaticon <https://www.flaticon.com/>`__.
| Sports icons for Canoeing, Kayaking and Rowing are made by `@Von-Birne <https://github.com/Von-Birne>`__.
| Sport icon for Halfbike is made by `@astridx <https://github.com/astridx>`__.

Sports available
----------------

Cycle sports
~~~~~~~~~~~~
.. versionadded:: 0.7.3 Cycling (Virtual)
.. versionadded:: 0.7.27 Cycling (Trekking)
.. versionadded:: 0.9.3 Halfbike
.. versionadded:: 0.5.0 Mountain Biking (Electric)

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 1
     - .. image:: ../_images/sports/cycling_sport.png
     - Cycling (Sport)
   * - 2
     - .. image:: ../_images/sports/cycling_transport.png
     - Cycling (Transport)
   * - 17
     - .. image:: ../_images/sports/cycling_trekking.png
     - Cycling (Trekking)
   * - 13
     - .. image:: ../_images/sports/cycling_virtual.png
     - Cycling (Virtual)
   * - 21
     - .. image:: ../_images/sports/halfbike.png
     - Halfbike
   * - 4
     - .. image:: ../_images/sports/mountain_biking.png
     - Mountain Biking
   * - 7
     - .. image:: ../_images/sports/mountain_biking_electric.png
     - Mountain Biking (Electric)


Foot sports
~~~~~~~~~~~
.. versionadded:: 0.5.0 Trail

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 3
     - .. image:: ../_images/sports/hiking.png
     - Hiking
   * - 5
     - .. image:: ../_images/sports/running.png
     - Running
   * - 8
     - .. image:: ../_images/sports/trail.png
     - Trail
   * - 6
     - .. image:: ../_images/sports/walking.png
     - Walking

Water sports
~~~~~~~~~~~~
.. versionadded:: 0.5.0 Rowing
.. versionadded:: 0.7.20 Open Water Swimming
.. versionadded:: 0.9.3 Canoeing and Kayaking
.. versionchanged:: 0.9.3 Modified Rowing image
.. versionadded:: 0.9.10 Windsurfing
.. versionadded:: 0.10.3 Standup paddleboarding
.. versionadded:: 1.1.0 Canoeing (Whitewater) and Kayaking (Whitewater)
.. versionchanged:: 1.1.0 Modified Canoeing and Kayaking images

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 20
     - .. image:: ../_images/sports/canoeing.png
     - Canoeing
   * - 26
     - .. image:: ../_images/sports/canoeing_whitewater.png
     - Canoeing (Whitewater)
   * - 19
     - .. image:: ../_images/sports/kayaking.png
     - Kayaking
   * - 27
     - .. image:: ../_images/sports/kayaking_whitewater.png
     - Kayaking (Whitewater)
   * - 16
     - .. image:: ../_images/sports/open_water_swimming.png
     - Open Water Swimming
   * - 11
     - .. image:: ../_images/sports/rowing.png
     - Rowing
   * - 23
     - .. image:: ../_images/sports/standup_paddleboarding.png
     - Standup Paddleboarding
   * - 22
     - .. image:: ../_images/sports/windsurfing.png
     - Windsurfing

Rackets sports
~~~~~~~~~~~~~~
.. versionadded:: 0.11.0 Tennis (Outdoor)
.. versionadded:: 1.0.0 Padel (Outdoor)

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 25
     - .. image:: ../_images/sports/padel_outdoor.png
     - Padel (Outdoor)
   * - 24
     - .. image:: ../_images/sports/tennis_outdoor.png
     - Tennis (Outdoor)

Winter sports and mountain sports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
.. versionadded:: 0.5.0 Skiing (Alpine) and Skiing (Cross Country)
.. versionadded:: 0.5.2 Snowshoes
.. versionadded:: 0.7.3 Mountaineering
.. versionadded:: 1.2.0 Ice Skating

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 28
     - .. image:: ../_images/sports/ice_skating.png
     - Ice Skating
   * - 14
     - .. image:: ../_images/sports/mountaineering.png
     - Mountaineering
   * - 9
     - .. image:: ../_images/sports/skiing_alpine.png
     - Skiing (Alpine)
   * - 10
     - .. image:: ../_images/sports/skiing_cross_country.png
     - Skiing (Cross Country)
   * - 12
     - .. image:: ../_images/sports/snowshoes.png
     - Snowshoes

Multi-activities sports
~~~~~~~~~~~~~~~~~~~~~~~

.. versionadded:: 0.8.7 Swimrun
.. versionadded:: 1.4.0 Triathlon and multi-activities sports support

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 18
     - .. image:: ../_images/sports/swimrun.png
     - Swimrun
   * - 30
     - .. image:: ../_images/sports/triathlon.png
     - Triathlon

When workouts are uploaded from a ``.fit`` file, segments are created for each activity based on ``Session`` data extracted from file.

.. note::
   Pause events are therefore ignored when creating segments in this case.

Transitions are also created as segments.

.. figure:: ../_images/multi-activities-segments.png
   :alt: List of segments for multi-activities sports

Statistics for each activity can also be displayed:

.. figure:: ../_images/multi-activities-segments-stats.png
   :alt: Table with statistics for Running and Open Water Swimming segment (Swimrun)

Otherwise, for other file formats, workouts are displayed as a single activity with no difference between segments.

Other sports
~~~~~~~~~~~~
.. versionadded:: 0.7.19 Paragliding
.. versionadded:: 1.2.0 Inline Skating

.. cssclass:: sports-table
.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Id
     - Icon
     - Name
   * - 29
     - .. image:: ../_images/sports/inline_skating.png
     - Inline Skating
   * - 15
     - .. image:: ../_images/sports/paragliding.png
     - Paragliding

Sports configuration
--------------------
.. versionchanged:: 0.8.0 added default equipment
.. versionchanged:: 1.1.0 added pace/speed display

It is possible to configure sport in user preferences (see `Account & preferences <account_and_preferences.html#sports-preferences>`__) :

- Sport color
- Active status
- Stopped speed threshold
- Default equipment
- Pace/Speed display

Photos
======

.. versionadded:: 1.3.0

| Up to 20 photos can be added to workouts.
| The supported extensions are ``.gif``, ``.jpeg``, ``.jpg``, ``.png`` and ``.webp``.
| By default, the maximum limit for upload is 5 MB (5,242,880 bytes).
| Depending on the image size in pixels, it can be resized.

.. note::

    The maximum limit can changed in the Application administration.

A description can be added to each photo (also used as alternative text (``alt`` attribute)):

.. figure:: ../_images/workout-media-form.png
   :alt: Form for a photo

Data entered and extracted
==========================

.. versionchanged:: 0.7.11 added Visual Crossing as weather provider
.. versionremoved:: 0.7.23 removed DarkSky as weather provider
.. versionchanged:: 0.8.0 added equipment
.. versionchanged:: 0.8.9 added workout description
.. versionchanged:: 0.8.9 added extraction of description from file
.. versionchanged:: 0.8.10 title can be entered when creation workout with file
.. versionchanged:: 0.9.0 added Markdown syntax for descriptions and private notes
.. versionchanged:: 0.11.0 Garmin mapping updated
.. versionchanged:: 1.1.0 added extraction of total calories from file, missing elevations

If present in .gpx, .tcx and .fit files, the source (application or device) is displayed.

.. note::
     .fit files from Garmin devices may contain product id instead of product name. The mapping between the product id and the product name allows the product name to be displayed instead, if available.

| If the name is present in the file, it is used as the workout title. Otherwise, a title is generated from the sport and workout date.
| Users can provide title while uploading file.

| Users can add description and private notes.
| A limited Markdown syntax can be used.

If present and no description is provided by the user, the description from the file is used as the workout description.

An `equipment <equipment.html>`__ can be associated with a workout. For now, only one equipment can be associated.

If present in .gpx, .tcx or .fit files, the total calories are extracted

.. note::

    The calories displayed correspond to the total active calories and resting calories.

If a weather provider is set by the administrator, the weather is extracted for the start and end points.

.. note::

    If the weather provider is enabled, it will be displayed on the **About** page.

Visibility levels
=================

.. versionadded:: 0.9.0
.. versionchanged:: 0.10.0 added visibility levels for heart rate
.. versionchanged:: 1.1.0 added visibility levels for total calories
.. versionchanged:: 1.3.0 added visibility levels for photos

Visibility level can be set separately for workout data, analysis and map:

- private: only owner can see data,
- followers only: only owner and followers can see data,
- public: anyone can see data even unauthenticated users.

| Workout visibility applies to title, description, records and workout data except elevation.
| Media visibility applies to photos displayed in workout cards (timeline, user profile) and workout details.
| Analysis visibility applies to chart data, elevation and segments, if workout is associated with a file.
| Map visibility applies to the map and photos coordinates, if workout is associated with a file.

.. note::
  | Default visibility is private. All workouts created before **FitTrackee** 0.9.0 are private.

In addition, the visibility level can be set for all workouts for heart rate (average and max values and values displayed in chart) and total calories (value displayed in the workout detail).

Default visibility can be set in the `user preferences <account_and_preferences.html#preferences>`__ and `sports preferences <account_and_preferences.html#sports-preferences>`__.

.. note::
  | A workout with a file whose visibility for map and analysis data does not allow them to be viewed appears as a workout without a file.
  | Max. speed and ascent/descent are returned regardless analysis visibility.

Users can report a workout that violates instance rules. This will send a notification to moderators and administrators.

.. important::
  | Please keep in mind that the server operating team or the moderation team may view content with restricted visibility.

Calculated data
===============

.. admonition:: Technical notes

  Related data are stored in database in metric system.

By default, **FitTrackee** extracts points from files and calculates all statistics using `gpxpy <https://github.com/tkrajina/gpxpy>`_.

This explains the differences between the statistics displayed by **FitTrackee** and those displayed by the app or device that originally recorded the file.
These differences are particularly noticeable for the duration of pauses and the maximum speed.

By default, extreme speed values (which may be related to GPS errors) are excluded, which also affects the maximum speed (and pace).

Some `preferences <account_and_preferences.html#preferences>`__ allow to change the default behavior.

Extracting statistics from the file
-----------------------------------
.. versionadded:: 1.4.0

In case of ``.fit`` files **only**, if the `preference <account_and_preferences.html#preferences>`__ "Workout statistics" is set to "From file", the statistics are not calculated by **FitTrackee**, but extracted from the file (``Session`` data).

.. note::
    | Statistics are always calculated for segments regardless of preferences, except in case of sports that combine multiple disciplines like **SwimRun** and **Triathlon**.
    | For these sports, if the distance for the last segment is missing (which can happen with some Suunto smartwatches), the statistics are calculated for that segment and "data partially extracted from file" is displayed in the workout details.

In addition, the preferences for the source and processing of elevation data are ignored.


Stopped speed threshold
-----------------------
.. versionchanged:: 0.5.0 added configuration

Stopped speed threshold affects speeds and durations calculation.

The value used by `gpxpy <https://github.com/tkrajina/gpxpy>`_ is not the default one for the following sports (0.1 km/h instead of 1 km/h):

- Hiking
- Mountaineering
- Open Water Swimming
- Padel (Outdoor)
- Paragliding
- Skiing (Cross Country)
- Snowshoes
- Swimrun
- Tennis (Outdoor)
- Trail
- Walking

.. note::
  | Stopped speed threshold can be overridden in user preferences (see `Account & preferences <account_and_preferences.html#sports-preferences>`__).
  | It is not possible to enter 0 as stopped speed threshold, as gpxpy ignores it when it is equal to 0.

Elevation
---------
.. versionchanged:: 1.0.6 elevation is not displayed for flatwater sports
.. versionchanged:: 1.1.0 add missing elevation and elevation data source change
.. versionchanged:: 1.4.0 allow smoothing to be applied regardless of elevation data source or missing elevation

Elevation-related data for racket sports (Outdoor Tennis and Padel), flatwater sports (Canoeing, Kayaking, Rowing, Open Water Swimming, Rowing and Standup Paddleboarding) and Ice Skating are not displayed if the file contains elevation

| If some elevation data are missing and an `elevation service <../installation/elevation.html>`__ is enabled by the administrators, the missing elevations can be retrieved on workout creation if the user `preference <account_and_preferences.html#preferences>`__ is set.
| In this case, all elevations are updated.
| This preference can also be applied to workouts for which no elevation data is missing.

.. note::

    The elevation services that are enabled are displayed on the **About** page.

Elevation data source can also be changed after creation, and smoothing can be applied regardless of elevation data.


Records
-------

.. versionchanged:: 0.6.11 added highest ascent record
.. versionchanged:: 1.1.0 added pace records

Depending on sports, following records are calculated:

- average speed
- average pace
- best pace
- farthest distance
- highest ascent
- longest duration
- maximum speed

.. note::
  Records may differ from records displayed by the application that originally generated the files.

Display
*******

Once created, the workout is displayed with the calculated data and, in the case of workouts created from a file, with a map and chart.

Example for a workout created with a .gpx file:

.. figure:: ../_images/workout-detail.png
   :alt: Workout Detail on FitTrackee

If the file contains multiple segments, each of them can be displayed.

Depending on preferences, data is displayed using the metric or imperial system.

Displayed data
==============
.. versionchanged:: 0.5.5 added wind direction
.. versionchanged:: 0.5.5 added equipment
.. versionchanged:: 0.10.0 added file source, heart rate, and cadence
.. versionchanged:: 0.11.0 added power
.. versionchanged:: 1.1.0 added pace and total calories

Depending on the sport and the method used to create the workout, the following data are displayed:

- if present, file source
- durations (moving and total durations and pauses)
- distance
- average and max. speeds (depending on sport or pace/display preference)
- average and best paces for the following sports (depending on pace/display preference):

  - Hiking
  - Running
  - Trail
  - Walking

- if present, min. and max. altitudes
- if present, ascent and descent
- if present, average and max. heart rate
- if present, average and max. cadence for the following sports:

  - Cycling (Sport)
  - Cycling (Trekking)
  - Cycling (Transport)
  - Cycling (Virtual)
  - Halfbike
  - Mountain Biking
  - Mountain Biking (Electric)
  - Hiking
  - Mountaineering
  - Snowshoes
  - Running
  - Trail
  - Walking
  - Open Water Swimming

- if present, average and max. power for the following sports:

  - Cycling (Sport)
  - Cycling (Trekking)
  - Cycling (Transport)
  - Cycling (Virtual)
  - Halfbike
  - Mountain Biking
  - Mountain Biking (Electric)

- if present, total calories
- | if present, weather data
  | Wind is displayed, with an arrow indicating the direction (a tooltip can be displayed with the direction that the wind is coming **from**).
- records

  .. note::
    Records may differ from records displayed by the application that originally generated the files.

- associated equipment, according to its visibility (equipment details are only visible to its owner)

.. note::
   | Source and average and max values for heart rate and cadence are not displayed for workouts created before v0.10.0.
   | Average and max values for power are not displayed for workouts created before v0.11.0.
   | Pace and total calories are not displayed for workouts created before v1.1.0.
   | Refreshing the workout allows these values to be calculated.


Map
===

.. versionchanged:: 0.5.0 added full screen and reset control
.. versionchanged:: 0.11.0 added heatmap for racket sports
.. versionchanged:: 1.3.0 photos with coordinates are displayed on map
.. versionchanged:: 1.4.0 added possibility to select a tile layer, when several tile providers are set

| A map is displayed for workout with a file with the tile server set by the administrators (OpenStreetMap's standard tile layer by default).
| Controls allow full screen view and position reset.
| If the sport is Outdoor Tennis or Padel, a heat map is also available.

If workout is associated to photos and those photos have GPS coordinates, they are displayed on the map.

.. figure:: ../_images/map-with-photos.png
   :alt: Map with photos

If several tile providers are set, the tile layer can be selected:

.. figure:: ../_images/map-tile-layers-menu.png
   :alt: Map menu displaying different tile layer



Chart
=====

.. versionchanged:: 0.10.0 added heart rate and cadence
.. versionchanged:: 0.11.0 added power and display preference for charts
.. versionchanged:: 1.1.0 added pace and total calories, change default value for charts display preference
.. versionchanged:: 1.2.0 zoom in and zoom reset added

A chart is displayed for workout with a file, depending on sport and available data:

- speed (by default, speed is not displayed when pace is displayed)
- pace
- elevation
- heart rate
- cadence
- power

.. note::

    Extreme values for pace (greater than 1:00:00/km or 1:00:00/mi) are not displayed on chart.

It is possible to zoom in and reset zoom:

.. figure:: ../_images/workout-chart-zoom-in.gif
   :alt: Zoom in and reset zoom on pace chart (animation)

.. note::

    On mobile devices, zoom is currently not enabled for now. The layout on mobile needs to be redesigned before this feature can be enabled.

Speed/pace, elevation, heart rate, cadence and power can be displayed on one chart or split on multiple charts.

.. figure:: ../_images/pace_elevation_on_same_chart.png
   :alt: Pace and elevation are displayed in the same chart.

The preferred display can be stored in a `user preference <account_and_preferences.html#preferences>`__.

Photos gallery
==============

.. versionadded:: 1.3.0

The photos, if present and visible according to the media visibility, are displayed between Analysis and Description.

.. figure:: ../_images/photos-gallery.png
   :alt: Photos gallery in Workout details

.. figure:: ../_images/photo-modal.png
   :alt: Photo displayed in Gallery modal

The workout owner can edit or delete image in modal.

Workout menu
============

.. versionchanged:: 0.5.1 added button for download
.. versionchanged:: 0.9.0 added like button
.. versionchanged:: 0.12.0 added refresh button
.. versionchanged:: 1.1.0 added button for elevation data source, file download updated

.. cssclass:: workout-buttons-table
.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Button
     - Action
   * - .. image:: ../_images/workout_buttons/workout_like.png
     - Like workout (only for authenticated users, depending on workout visibility)
   * - .. image:: ../_images/workout_buttons/workout_download.png
     - Download the original workout file or the generated .gpx file (only for workout owner)
   * - .. image:: ../_images/workout_buttons/workout_edition.png
     - Edit workout (only for workout owner)
   * - .. image:: ../_images/workout_buttons/workout_refresh.png
     - Refresh workout (only for workout owner)
   * - .. image:: ../_images/workout_buttons/workout_elevation_data_source.png
     - Change elevation data source workout (only for workout owner, if elevation service is set)
   * - .. image:: ../_images/workout_buttons/workout_delete.png
     - Delete workout (only for workout owner)
   * - .. image:: ../_images/workout_buttons/workout_report.png
     - Report workout (only for authenticated users except the workout owner, depending on workout visibility)


Edition and deletion
********************

.. versionchanged:: 0.12.0 added workout refresh
.. versionchanged:: 1.1.0 added the ability to change the altitude data source, recalculating values when changing sports.
.. versionchanged:: 1.2.0 added the ability to add, update and remove photos.

Workout can be edited:

- sport
- title
- equipment
- description
- private notes
- workout visibility
- analysis visibility
- map visibility
- date (only workouts without gpx)
- duration (only workouts without gpx)
- distance (only workouts without gpx)
- ascent and descent (only workouts without gpx)
- photos

| Some values are only calculated when creating a workout or changing sports.
| The previously uploaded workouts are not updated in the following cases:

- updating some preferences ("max. speed calculation strategy" and "pause events triggering segment creation"),
- updating stopped speed threshold in sport preferences (used to calculate pauses),
- configuring a weather data provider,
- some new features,
- Garmin device mappings update,
- bug fixes on file processing.

The calculated data can be refreshed by clicking on **Refresh** button and weather data fetched (if provider is set and the workout does not have weather data).

.. note::
  | A `CLI command <../cli.html#ftcli-workouts-refresh>`__ is available to refresh several workouts depending on options.

  .. warning::
     If a weather data provider is defined and the ``--with-weather`` option is provided and/or an Elevation API URL is set and ``--with-elevation`` option is provided, the rate limit may be reached, resulting in API rate limit errors when a large number of workouts is refreshed.

| The elevation data source can be changed if an `elevation service <../installation/elevation.html>`__ is enabled by the administrators.
| In this case, the available services are displayed after clicking on the button **Change elevation data source**:

.. figure:: ../_images/elevations-choices.png
   :alt: List of available elevation sources

It is also possible to get the elevation again from the file.

A workout can be deleted by clicking on the **Delete** button.