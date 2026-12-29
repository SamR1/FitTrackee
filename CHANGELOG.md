# Change log

## Version 1.4.1 (2026/12/29)

This version includes several changes, bug and security fixes, thanks to the reporters.

**Warning**:
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Details 

- The confirmation process for account activation or email address update has changed.
  All previously issued confirmation tokens are no longer valid.
  For confirmation account, a new email can be requested if email sending is enabled. Otherwise, an administrator can activate the account via the [CLI](https://docs.fittrackee.org/en/cli.html#ftcli-users-update).
  To update email address, a new change can be made in the User account.

- German translation updates contain multiple changes including:
  - "Workout" → "Aktivität",
  - "Puls" → "Herzfrequenz".
  In a next version, "Workout" will be replaced with "Activity" (see [#1273](https://codeberg.org/FitTrackee/FitTrackee/issues/1273)).

- A new environment variable, [`GUNICORN_BIND`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-GUNICORN_BIND), has been added to allow using a Unix socket with Gunicorn.

### Security

* [PR#1276](https://codeberg.org/FitTrackee/FitTrackee/pulls/1276) - update visibilities levels according to parent visibility ([GHSA-r474-2945-r94v](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-r474-2945-r94v))
* [PR#1277](https://codeberg.org/FitTrackee/FitTrackee/pulls/1277) - prevent workouts or comments from suspended user from being displayed ([GHSA-7gwj-hp5p-jxhj](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-7gwj-hp5p-jxhj))
* [PR#1278](https://codeberg.org/FitTrackee/FitTrackee/pulls/1278) - fix EXIF data removal from images ([GHSA-p5xj-cf7f-x527](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-p5xj-cf7f-x527))
* [PR#1279](https://codeberg.org/FitTrackee/FitTrackee/pulls/1279) - fix OAuth2 tokens revocation on password update ([GHSA-wqpx-xf97-8365](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-wqpx-xf97-8365))
* [PR#1280](https://codeberg.org/FitTrackee/FitTrackee/pulls/1280) - prevent a moderator to demote an administrator ([GHSA-hrgh-qc7c-j39q](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-hrgh-qc7c-j39q))
* [PR#1281](https://codeberg.org/FitTrackee/FitTrackee/pulls/1281) - add purpose and expiration to confirmation tokens ([GHSA-5p4q-5p6h-vq5v](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-5p4q-5p6h-vq5v))

### Bugs Fixed

* [PR#1274](https://codeberg.org/FitTrackee/FitTrackee/pulls/1274) - Fix static map generation with OpenStreetMap (fr)

### Translations

* [#1248](https://codeberg.org/FitTrackee/FitTrackee/issues/1248) - German translation: terminology for “workout”
* [PR#1268](https://codeberg.org/FitTrackee/FitTrackee/pulls/1268) - Translations update from Hosted Weblate (Chinese (Simplified Han script), Dutch and Galician)
* [PR#1269](https://codeberg.org/FitTrackee/FitTrackee/pulls/1269) - Translations update from Hosted Weblate (Basque and Croatian)
* [PR#1272](https://codeberg.org/FitTrackee/FitTrackee/pulls/1272) - Translations update from Hosted Weblate (Dutch and German)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 48%
- Catalan: 55%
- Chinese (Simplified): 94%
- Croatian: 97%
- Czech: 47%
- Dutch: 97%
- English: 100%
- French: 100%
- Galician: 99%
- German: 99%
- Italian: 95%
- Kabyle: 5%
- Norwegian Bokmål: 40%
- Polish: 95%
- Portuguese: 48%
- Russian: 90%
- Spanish: 64%
- Turkish: 94%

### Misc

* [58f37b5](https://codeberg.org/FitTrackee/FitTrackee/commit/58f37b524d1f17f0f66bccb50f2b99d994ebf886) - fix package classifiers
* [#1271](https://codeberg.org/FitTrackee/FitTrackee/issues/1271) - Allow configuring Gunicorn on a Unix socket


Thanks to the contributors:
- [@flytothehighest](https://github.com/flytothehighest)
- [@forbiddenlake](https://codeberg.org/forbiddenlake)
- [@ghose](https://codeberg.org/ghose)
- [@iggydev](https://github.com/iggydev)
- [@PeterPwr](https://codeberg.org/PeterPwr)
- aisaivia
- Jef Verelst


## Version 1.4.0 (2026/12/06)

This version includes several changes including a new sport (Triathlon), a heatmap of all the user's workouts (thanks to @fxgsell) and the ability to configure multiple tile servers for maps, **which require actions before upgrading**.

It also includes a security fix ([GHSA-2cxc-7x3v-v73f](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-2cxc-7x3v-v73f)).

**Warning**:

- **Node 20** is no longer supported.
- This version drops support for **Python 3.11** and adds support for **Python 3.15**.
- This version drops support for **PostgreSQL 14** and adds support for **PostgreSQL 19** and **PostGIS 3.7**.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

**Note**: 
- After the update, all logged-in users will be logged out.
- This release note includes the changes from the beta versions.

### Details 

#### Heatmap

For the heatmap, two environment variables have been added: [`HEATMAP_BASE_ZOOM`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-HEATMAP_BASE_ZOOM) and [`ENABLE_HEATMAP`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_HEATMAP).

Depending on server capabilities, `ENABLE_HEATMAP` can be set to `True` and `HEATMAP_BASE_ZOOM` value changed.  
A new command has also been added to the Workouts CLI to allow heatmap cells (re-)generation.

In case of the tile providers, several actions are possible depending on existing configuration.
If a tile provider has been specified, the previous environment variables are deprecated and replaced by variables beginning with [`CUSTOM_TILE_PROVIDER_`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-CUSTOM_TILE_PROVIDER_ATTRIBUTION).

The necessary steps are detailed in the documentation: [Upgrading to 1.4.0](https://docs.fittrackee.org/en/installation/upgrade.html#upgrading-to-1-4-x).

#### Session duration

This version also introduces the environment variable [`JWT_SESSION_DURATION`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-JWT_SESSION_DURATION), allowing the administrators to set users session duration.  
If the value is not set, the default session duration is 60 minutes.

### Security

* [PR#1256](https://codeberg.org/FitTrackee/FitTrackee/pulls/1256) - invalidate sessions on password update

### Features and enhancements

* [#39](https://codeberg.org/FitTrackee/FitTrackee/issues/39) - Workouts heatmap
* [#953](https://codeberg.org/FitTrackee/FitTrackee/issues/953) - Add possibility to set multiples tile servers
* [#1069](https://codeberg.org/FitTrackee/FitTrackee/issues/1069) - Display workout stats from fit file
* [#1168](https://codeberg.org/FitTrackee/FitTrackee/issues/1168) - Visibility levels by sport
* [#1176](https://codeberg.org/FitTrackee/FitTrackee/issues/1176) - Average cadence on graphs
* [#1198](https://codeberg.org/FitTrackee/FitTrackee/issues/1198) - add elevation gains to the filters and the sort dropdown in the Workouts list
* [PR#1200](https://codeberg.org/FitTrackee/FitTrackee/pulls/1200) & [PR#1223](https://codeberg.org/FitTrackee/FitTrackee/pulls/1223) - Allow smoothing to be applied regardless of elevation data source.
* [#1201](https://codeberg.org/FitTrackee/FitTrackee/issues/1201) - Handle sport with multi-activities
* [#1206](https://codeberg.org/FitTrackee/FitTrackee/issues/1206) - New sport: Triathlon
* [#1261](https://codeberg.org/FitTrackee/FitTrackee/issues/1261) - Allow to configure session duration

### Bugs Fixed

* [#1180](https://codeberg.org/FitTrackee/FitTrackee/issues/1180) - Incorrect German capitalization caused by text-transform: lowercase
* [#1183](https://codeberg.org/FitTrackee/FitTrackee/issues/1183) - Calculated ascent is off by an order of magnitude when importing from FIT file
* [#1258](https://codeberg.org/FitTrackee/FitTrackee/issues/1258) - Don't pull weather from weather service for virtual activities

### Translations

* [PR#1263](https://codeberg.org/FitTrackee/FitTrackee/pulls/1263) - Init Lithuanian translations files
* [PR#1267](https://codeberg.org/FitTrackee/FitTrackee/pulls/1267) - Cleanup translation files

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 48%
- Catalan: 55%
- Chinese (Simplified): 94%
- Croatian: 96%
- Czech: 47%
- Dutch: 95%
- English: 100%
- French: 100%
- Galician: 96%
- German: 94%
- Italian: 95%
- Kabyle: 5%
- Norwegian Bokmål: 40%
- Polish: 95%
- Portuguese: 48%
- Russian: 90%
- Spanish: 64%
- Turkish: 94%


### Misc

* [#1166](https://codeberg.org/FitTrackee/FitTrackee/issues/1166) - Drop support for Node 20
* [#1249](https://codeberg.org/FitTrackee/FitTrackee/issues/1249) - Drop support for Python 3.11 and add support for 3.15
* [#1260](https://codeberg.org/FitTrackee/FitTrackee/issues/1260) - Add support for PostgreSQL 19 & PostGIS 3.7 and drop PostgreSQL 14

Thanks to the contributors:
- [@fxgsell](https://codeberg.org/fxgsell)

And thanks to the beta-testers for feedback.


## Version 1.3.9 (2026/12/06)

This version includes security fixes, thanks to the reporters.

### Security

* [PR#1264](https://codeberg.org/FitTrackee/FitTrackee/pulls/1264) - do not return suspended workout in RSS/Atom feeds (thanks to [@Jostar2](https://github.com/Jostar2) for the report)
* [PR#1265](https://codeberg.org/FitTrackee/FitTrackee/pulls/1265) - add additional checks on archives (kmz, zip) (thanks to [@SaLeH0xfr](https://github.com/SaLeH0xfr) for the report)

### Bugs Fixed

* [PR#1266](https://codeberg.org/FitTrackee/FitTrackee/pulls/1266) - fix KML file parsing when file contains only one type of extended data

### Translations

* [PR#1254](https://codeberg.org/FitTrackee/FitTrackee/pulls/1254) - Translations update from Hosted Weblate (Basque)
* [ad89894](https://codeberg.org/FitTrackee/FitTrackee/commit/ad898942a71902b273b15e5d4939c1956c14ec8d) - fix fr translations

Translation status for languages available on the interface:
- Basque: 100%
- Bulgarian: 50%
- Catalan: 57%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 99%
- Portuguese: 50%
- Russian: 94%
- Spanish: 66%
- Turkish: 100%

Thanks to the contributors:
- aisaivia


## Version 1.4.0b2 (2026/11/04)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Notes**: 
- This version also includes the changes from the versions 1.3.5 to 1.3.8.
- This version drops support for Python 3.11 and adds support for Python 3.15.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Bugs Fixed

* [PR#1217](https://codeberg.org/FitTrackee/FitTrackee/pulls/1217) - prevent elevation data from being smoothed again on refresh
* [PR#1218](https://codeberg.org/FitTrackee/FitTrackee/pulls/1218) - fix migration adding 'elevation_processing'
* [#1219](https://codeberg.org/FitTrackee/FitTrackee/issues/1219) - [Sunnto] Sports are not detected correctly for multi-activities sports
* [#1220](https://codeberg.org/FitTrackee/FitTrackee/issues/1220) - [Sunnto] The distance of the last segment can be null when the statistics are extracted from the file
* [PR#1223](https://codeberg.org/FitTrackee/FitTrackee/pulls/1223) - allow to change elevation data source and smoothing to be applied regardless missing elevation
* [PR#1256](https://codeberg.org/FitTrackee/FitTrackee/pulls/1256) - invalidate sessions on password update

### Translations

* [PR#1254](https://codeberg.org/FitTrackee/FitTrackee/pulls/1254) - Translations update from Hosted Weblate (Basque)

### Misc

* [#1249](https://codeberg.org/FitTrackee/FitTrackee/issues/1249) - Drop support for Python 3.11 and add support for 3.15

Thanks to the contributors:
- aisaivia

And thanks to the beta-testers for feedback.


## Version 1.3.8 (2026/11/01)

### Bugs Fixed

* [1252](https://codeberg.org/FitTrackee/FitTrackee/issues/1252) - Sports list is empty in User sports preferences 

### Translations

* [PR#1250](https://codeberg.org/FitTrackee/FitTrackee/pulls/1250) - Translations update from Hosted Weblate (German)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 50%
- Catalan: 57%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 99%
- Portuguese: 50%
- Russian: 94%
- Spanish: 66%
- Turkish: 100%


Thanks to the contributors:
- [@PeterPwr](https://codeberg.org/PeterPwr)

## Version 1.3.7 (2026/10/31)

This version includes a security fix ([GHSA-ff84-h4hf-gmxv](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-ff84-h4hf-gmxv)), thanks to [@ruben0315R](https://github.com/ruben0315R) for the report.

**Note:**  
- FitTrackee does not yet support **Python 3.15**.

### Security

* [PR#1246](https://codeberg.org/FitTrackee/FitTrackee/pulls/1246) - Check authentication token type

### Bugs Fixed

* [#1230](https://codeberg.org/FitTrackee/FitTrackee/issues/1230) - Media files stay on disk after media_attachment_ids: []
* [#1231](https://codeberg.org/FitTrackee/FitTrackee/issues/1231) - API answers 500 to unknown keys on /api/workouts/no_gpx and to undecodable workout ids
* [PR#1238](https://codeberg.org/FitTrackee/FitTrackee/pulls/1238) - fix login page redirection
* [PR#1245](https://codeberg.org/FitTrackee/FitTrackee/pulls/1245) - Handle logout on error
* [PR#1247](https://codeberg.org/FitTrackee/FitTrackee/pulls/1247) - Add checks on media and map file visibility
* [ddd8a03](https://codeberg.org/FitTrackee/FitTrackee/commit/ddd8a038308134e21eb0e78287177ddbd9d5bb8b) - fix display after token expiration

### Translations

* [PR#1237](https://codeberg.org/FitTrackee/FitTrackee/pulls/1237) - Translations update from Hosted Weblate (Croatian, Galician and Italian) 
* [PR#1244](https://codeberg.org/FitTrackee/FitTrackee/pulls/1244) - Translations update from Hosted Weblate (Turkish)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 50%
- Catalan: 57%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 99%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 99%
- Portuguese: 50%
- Russian: 94%
- Spanish: 66%
- Turkish: 100%


Thanks to the contributors:
- [@ghose](https://codeberg.org/ghose)
- [@iggydev](https://github.com/iggydev)
- [@ildave](https://github.com/ildave)
- Muhammet Savaş


## Version 1.3.6 (2026/10/11)

This version contains JWT handling rewrite and several security fixes ([GHSA-r64h-qmpx-3m36](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-r64h-qmpx-3m36), [GHSA-rg49-m6q7-w94p](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-rg49-m6q7-w94p) and [GHSA-7949-4q4c-mp6h](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-7949-4q4c-mp6h)), thanks to [@SounLabs](https://github.com/SounLabs) and [@0xnh4tty](https://github.com/0xnh4tty) for the reports.

It also introduces a new environment variable `JWT_SECRET_KEY`, see [documentation](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-JWT_SECRET_KEY), 

**Warning**:
- An SSL certificate is now required in a production environment.


**Notes**:
- After the update, all logged-in users will be logged out.
- A message will appear on the Dashboard indicating that the privacy policy has been updated.

### Security

* [PR#1235](https://codeberg.org/FitTrackee/FitTrackee/pulls/1235) - JWT handling rewrite
  * fix reset password reset by adding missing `type` claim 
  * fix OAuth2 client token revocation and lifecycle
* [01aab15](https://codeberg.org/FitTrackee/FitTrackee/commit/01aab1593330c8b73a091baf69906d7f5a079cda) - check image pixels size
* [030f21e](https://codeberg.org/FitTrackee/FitTrackee/commit/030f21ecc0cb4492d5c0eb58e5c39e7c887adc25) - return personal records and totals only for authenticated user

### Enhancement

* [PR#1235](https://codeberg.org/FitTrackee/FitTrackee/pulls/1235) - JWT handling rewrite
  * move JWT to cookie and shorten JWT lifespan
  * update privacy policy

### Translations

* [PR#1226](https://codeberg.org/FitTrackee/FitTrackee/pulls/1226) - Translations update from Hosted Weblate (Galician and German)
* [PR#1227](https://codeberg.org/FitTrackee/FitTrackee/pulls/1227) - Translations update from Hosted Weblate (Croatian)
* [PR#1234](https://codeberg.org/FitTrackee/FitTrackee/pulls/1234) - Translations update from Hosted Weblate (Chinese (Simplified Han script))

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 50%
- Catalan: 57%
- Chinese (Simplified): 99%
- Croatian: 99%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 99%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 99%
- Portuguese: 50%
- Russian: 94%
- Spanish: 66%
- Turkish: 3%

### Documentation

* [52ae261](https://codeberg.org/FitTrackee/FitTrackee/commit/52ae261d22b189d4108196ef108ec1533fe7be8a) - update X-Forwarded-For in nginx example & API rate limits docs
* [18a9071](https://codeberg.org/FitTrackee/FitTrackee/commit/18a90716272f9306d862cdab9417af1280e168f1) - fix http2 directive in nginx example


Thanks to the contributors:
- [@flytothehighest](https://github.com/flytothehighest)
- [@ghose](https://codeberg.org/ghose)
- [@iggydev](https://github.com/iggydev)
- [@PeterPwr](https://codeberg.org/PeterPwr)


## Version 1.3.5 (2026/09/09)

This version contains a security fix ([GHSA-p67x-83gj-56rg](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-p67x-83gj-56rg)).  
Thanks to [@0xnh4tty](https://github.com/0xnh4tty) for the report.

### Security

* [PR#1225](https://codeberg.org/FitTrackee/FitTrackee/pulls/1225) - Allow only a limited number of OAuth 2.0 redirect URI schemes

### Bugs Fixed

* [PR#1205](https://codeberg.org/FitTrackee/FitTrackee/pulls/1205) - @pytest.mark.parametrize: compatibility with 9.1.1
* [PR#1208](https://codeberg.org/FitTrackee/FitTrackee/pulls/1208) - Display media only on workouts details

### Translations

* [PR#1210](https://codeberg.org/FitTrackee/FitTrackee/pulls/1210) - Translations update from Hosted Weblate (Polish)
* [PR#1213](https://codeberg.org/FitTrackee/FitTrackee/pulls/1213) - Init Tamil translations files
* [PR#1216](https://codeberg.org/FitTrackee/FitTrackee/pulls/1216) - Translations update from Hosted Weblate (Polish)
* [PR#1221](https://codeberg.org/FitTrackee/FitTrackee/pulls/1221) - Translations update from Hosted Weblate (Turkish)
* [PR#1222](https://codeberg.org/FitTrackee/FitTrackee/pulls/1222) - Translations update from Hosted Weblate (Turkish)

Translation status for languages available on the interface:
- Basque: 97%
- Bulgarian: 50%
- Catalan: 58%
- Chinese (Simplified): 99%
- Croatian: 99%
- Czech: 49%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 99%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 99%
- Portuguese: 50%
- Russian: 94%
- Spanish: 67%
- Turkish: 3%

### Misc

* [PR#1214](https://codeberg.org/FitTrackee/FitTrackee/pulls/1214) - update token expiration duration

Thanks to the contributors:
- [@easytigrrr](https://github.com/easytigrrr)
- [@egeguenes](https://github.com/egeguenes)
- [@tebriel](https://codeberg.org/tebriel)
- Rybomir Sledzioski


## Version 1.4.0b1 (2026/08/23)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

This version includes several changes including a heatmap of all the user's workouts (thanks to @fxgsell) and the ability to configure multiple tile servers for maps, which require actions before upgrading.

For the heatmap, two environment variables have been added: [`HEATMAP_BASE_ZOOM`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-HEATMAP_BASE_ZOOM) and [`ENABLE_HEATMAP`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_HEATMAP).

Depending on server capabilities, `ENABLE_HEATMAP` can be set to `True` and `HEATMAP_BASE_ZOOM` value changed.  
A new command has also been added to the Workouts CLI to allow heatmap cells (re-)generation.

In case of the tile providers, several actions are possible depending on existing configuration.
If a tile provider has been specified, the previous environment variables are deprecated and replaced by variables beginning with [`CUSTOM_TILE_PROVIDER_`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-CUSTOM_TILE_PROVIDER_ATTRIBUTION).

The necessary steps are detailed in the documentation: [Upgrading to 1.4.0](https://docs.fittrackee.org/en/installation/upgrade.html#upgrading-to-1-4-x).

**Warning**:

- **Node 20** is no longer supported.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 


### Features and enhancements

* [#39](https://codeberg.org/FitTrackee/FitTrackee/issues/39) - Workouts heatmap
* [#953](https://codeberg.org/FitTrackee/FitTrackee/issues/953) - Add possibility to set multiples tile servers
* [#1069](https://codeberg.org/FitTrackee/FitTrackee/issues/1069) - Display workout stats from fit file
* [#1168](https://codeberg.org/FitTrackee/FitTrackee/issues/1168) - Visibility levels by sport
* [#1176](https://codeberg.org/FitTrackee/FitTrackee/issues/1176) - Average cadence on graphs
* [#1198](https://codeberg.org/FitTrackee/FitTrackee/issues/1198) - add elevation gains to the filters and the sort dropdown in the Workouts list
* [PR#1200](https://codeberg.org/FitTrackee/FitTrackee/pulls/1200) - Allow smoothing to be applied regardless of elevation data source
* [#1201](https://codeberg.org/FitTrackee/FitTrackee/issues/1201) - Handle sport with multi-activities
* [#1206](https://codeberg.org/FitTrackee/FitTrackee/issues/1206) - New sport: Triathlon

### Bugs Fixed

* [#1180](https://codeberg.org/FitTrackee/FitTrackee/issues/1180) - Incorrect German capitalization caused by text-transform: lowercase
* [#1183](https://codeberg.org/FitTrackee/FitTrackee/issues/1183) - Calculated ascent is off by an order of magnitude when importing from FIT file
* [PR#1205](https://codeberg.org/FitTrackee/FitTrackee/pulls/1205) - @pytest.mark.parametrize: compatibility with 9.1.1
* [PR#1208](https://codeberg.org/FitTrackee/FitTrackee/pulls/1208) - Display media only on workouts details

### Translations

* [PR#1210](https://codeberg.org/FitTrackee/FitTrackee/pulls/1210) - Translations update from Hosted Weblate (Polish)
* [PR#1213](https://codeberg.org/FitTrackee/FitTrackee/pulls/1213) - Init Tamil translations files

### Misc

* [#1166](https://codeberg.org/FitTrackee/FitTrackee/issues/1166) - Drop support for Node 20
* [PR#1214](https://codeberg.org/FitTrackee/FitTrackee/pulls/1214) - update token expiration duration

Thanks to the contributors:
- [@easytigrrr](https://github.com/easytigrrr)
- [@fxgsell](https://codeberg.org/fxgsell)
- [@tebriel](https://codeberg.org/tebriel)


## Version 1.3.4 (2026/07/29)

This version contains a security fix ([GHSA-rc38-72q6-pc7w](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-rc38-72q6-pc7w)).  
Thanks to [@soh3e](https://github.com/soh3e) for the report.

**Warning**:
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Security

* [PR#1203](https://codeberg.org/FitTrackee/FitTrackee/pulls/1203) - Fix blacklisting token on logout


## Version 1.3.3 (2026/07/14)

This version contains fixes including a security fix ([GHSA-ccv3-xq4j-5gw7](https://github.com/SamR1/FitTrackee/security/advisories/GHSA-ccv3-xq4j-5gw7)).  
Thanks to [@pythonruban](https://github.com/pythonruban) for the report.

### Security

* [PR#1196](https://codeberg.org/FitTrackee/FitTrackee/pulls/1196) - Return chart data according to map visibility level

### Bugs Fixed

* [PR#1195](https://codeberg.org/FitTrackee/FitTrackee/pulls/1195) - Forward cache headers for map tiles

### Translations

* [PR#1175](https://codeberg.org/FitTrackee/FitTrackee/pulls/1175) - Translations update from Hosted Weblate (German)
* [PR#1179](https://codeberg.org/FitTrackee/FitTrackee/pulls/1179) - Translations update from Hosted Weblate (Chinese (Simplified Han script))
* [PR#1181](https://codeberg.org/FitTrackee/FitTrackee/pulls/1181) - Translations update from Hosted Weblate (German)
* [PR#1186](https://codeberg.org/FitTrackee/FitTrackee/pulls/1186) - Translations update from Hosted Weblate (Polish)
* [PR#1190](https://codeberg.org/FitTrackee/FitTrackee/pulls/1190) - Init Belarusian translations files
* [PR#1192](https://codeberg.org/FitTrackee/FitTrackee/pulls/1192) - Translations update from Hosted Weblate (Russian)

Translation status for languages available on the interface:
- Basque: 97%
- Bulgarian: 50%
- Catalan: 58%
- Chinese (Simplified): 100%
- Croatian: 100%
- Czech: 49%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 93%
- Portuguese: 50%
- Russian: 94%
- Spanish: 67%
- Turkish: 1%

Thanks to the contributors:
- [@PeterPwr](https://codeberg.org/PeterPwr)
- [@poesty](https://codeberg.org/poesty)
- [@sikmir](https://codeberg.org/sikmir)
- Sylwester Wieczorek


## Version 1.3.2 (2026/05/24)

### Bugs Fixed

* [#1164](https://codeberg.org/FitTrackee/FitTrackee/issues/1164) - Can no longer use GPX-Tracks recorded by OSMAnd 

### Translations

* [PR#1165](https://codeberg.org/FitTrackee/FitTrackee/pulls/1165) - Translations update from Hosted Weblate (Catalan and Dutch)

Translation status for languages available on the interface:
- Basque: 97%
- Bulgarian: 50%
- Catalan: 58%
- Chinese (Simplified): 95%
- Croatian: 100%
- Czech: 49%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 92%
- Portuguese: 50%
- Russian: 93%
- Spanish: 67%
- Turkish: 1%

### Misc

* [PR#1171](https://codeberg.org/FitTrackee/FitTrackee/pulls/1171) - update CI workflows

Thanks to the contributors:
- [@ArnyminerZ](https://github.com/ArnyminerZ)
- [@wetenschaap](https://github.com/wetenschaap)


## Version 1.3.1 (2026/05/20)

### Bugs Fixed

* [#1151](https://codeberg.org/FitTrackee/FitTrackee/issues/1151) - Error on image upload
* [PR#1158](https://codeberg.org/FitTrackee/FitTrackee/pulls/1158) - check if SENDER_EMAIL is set when EMAIL_URL is set
* [#1161](https://codeberg.org/FitTrackee/FitTrackee/issues/1161) - Images are not deleted when the workout is deleted

### Translations

* [PR#1153](https://codeberg.org/FitTrackee/FitTrackee/pulls/1153) - Translations update from Hosted Weblate (Croatian, Galician and German)
* [PR#1156](https://codeberg.org/FitTrackee/FitTrackee/pulls/1156) - Translations update from Hosted Weblate (French and German)

Translation status for languages available on the interface:
- Basque: 97%
- Bulgarian: 50%
- Catalan: 33%
- Chinese (Simplified): 95%
- Croatian: 100%
- Czech: 49%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 92%
- Portuguese: 50%
- Russian: 93%
- Spanish: 67%
- Turkish: 1%

### Documentation

* [PR#1154](https://codeberg.org/FitTrackee/FitTrackee/pulls/1154) - add EMAIL_SENDER as another required variable to be set

### Misc

* [PR#1159](https://codeberg.org/FitTrackee/FitTrackee/pulls/1159) - update PostgreSQL and PostGIS version
* [9108042](https://codeberg.org/FitTrackee/FitTrackee/commit/91080424f9f48b7c071cf7faca26b0603c75bf87) - CI - update Forgejo actions to allow manual triggering

Thanks to the contributors:
- [@djschny](https://codeberg.org/djschny)
- [@ghose](https://codeberg.org/ghose)
- [@iggydev](https://github.com/iggydev)
- [@PeterAuer](https://codeberg.org/PeterAuer)


## Version 1.3.0 (2026/05/17)

FitTrackee now allows you to add photos to workouts 🖼️.  
The character limit for equipment description and bio has been increased, and Markdown syntax is now supported.  
In addition, all fields that support Markdown syntax can be previewed before submission.  
An Atom feed is also available in addition to the RSS feed on the User profile.

**Warning**:
- **Python 3.10** is no longer supported.
- **libmagic** is now required.
- Installation from source code on production now requires Node (see instructions in [documentation](https://docs.fittrackee.org/en/installation/installation.html#from-sources)).
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 
  
**Note**: This release note includes the changes from the beta versions.

### Features and enhancements

* [#60](https://codeberg.org/FitTrackee/FitTrackee/issues/60) - Display photos related to workouts
* [#1117](https://codeberg.org/FitTrackee/FitTrackee/issues/1117) - allow for longer equipment description
* [#1120](https://codeberg.org/FitTrackee/FitTrackee/issues/1120) - Add Atom feed to user profile
* [#1132](https://codeberg.org/FitTrackee/FitTrackee/issues/1132) - Add Markdown syntax to Bio
* [#1139](https://codeberg.org/FitTrackee/FitTrackee/issues/1139) - add preview when Markdown syntax is enabled
* [PR#1140](https://codeberg.org/FitTrackee/FitTrackee/pulls/1140) - add Open Graph tags to improve link sharing

### Translations

* [PR#1115](https://codeberg.org/FitTrackee/FitTrackee/pulls/1115) - Translations update from Hosted Weblate (German)
* [PR#1147](https://codeberg.org/FitTrackee/FitTrackee/pulls/1147) - Translations update from Hosted Weblate (French)
* [PR#1148](https://codeberg.org/FitTrackee/FitTrackee/pulls/1148) - Translations update from Hosted Weblate (French and Russian) 

Translation status for languages available on the interface:
- Basque: 97%
- Bulgarian: 50%
- Catalan: 33%
- Chinese (Simplified): 95%
- Croatian: 99%
- Czech: 49%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 98%
- German: 98%
- Italian: 97%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 92%
- Portuguese: 50%
- Russian: 93%
- Spanish: 67%
- Turkish: 1%

### Misc

* [#1107](https://codeberg.org/FitTrackee/FitTrackee/issues/1107) - Drop support for Python 3.10
* [PR#1119](https://codeberg.org/FitTrackee/FitTrackee/pulls/1119) - Remove dist directory from repository
* [PR#1122](https://codeberg.org/FitTrackee/FitTrackee/pulls/1122) - Remove documentation directory
* [PR#1127](https://codeberg.org/FitTrackee/FitTrackee/pulls/1127) - update repository URLs and documentation
* [PR#1135](https://codeberg.org/FitTrackee/FitTrackee/pulls/1135) - Update repository logo in About page
* [PR#1142](https://codeberg.org/FitTrackee/FitTrackee/pulls/1142) - CI - move lightweight workflows to Forgejo Actions
* [PR#1145](https://codeberg.org/FitTrackee/FitTrackee/pulls/1145) - CI - move publishing of packages and images into a dedicated workflow

Thanks to the contributors:
- [@PeterAuer](https://github.com/PeterAuer)

And thanks to the beta-testers for feedback.


## Version 1.3.0b4 (2026/05/14)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Features and enhancements

* [#1139](https://codeberg.org/FitTrackee/FitTrackee/issues/1139) - add preview when Markdown syntax is enabled
* [PR#1140](https://codeberg.org/FitTrackee/FitTrackee/pulls/1140) - add Open Graph tags to improve link sharing

### Bugs Fixed

* [PR#1141](https://codeberg.org/FitTrackee/FitTrackee/pulls/1141) - fix photos link in workout card when it is displayed in the User Profile

### Misc

* [PR#1142](https://codeberg.org/FitTrackee/FitTrackee/pulls/1142) - CI - move lightweight workflows to Forgejo Actions
* [PR#1145](https://codeberg.org/FitTrackee/FitTrackee/pulls/1145) - CI - move publishing of packages and images into a dedicated workflow


## Version 1.3.0b3 (2026/05/08)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Warning**:
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Features and enhancements

* [#1132](https://codeberg.org/FitTrackee/FitTrackee/issues/1132) - Add Markdown syntax to Bio

### Bugs Fixed

* [#1133](https://codeberg.org/FitTrackee/FitTrackee/issues/1133) - image description is not displayed when updating a workout
* [PR#1138](https://codeberg.org/FitTrackee/FitTrackee/pulls/1138) - fix keyboard navigation in gallery modal when photo has description

### Misc

* [PR#1135](https://codeberg.org/FitTrackee/FitTrackee/pulls/1135) - Update repository logo in About page


## Version 1.3.0b2 (2026/05/05)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Bugs Fixed

* [#1129](https://codeberg.org/FitTrackee/FitTrackee/issues/1129) - js assets are missing in wheel


## Version 1.3.0b1 (2026/05/04)

**Warning**:
- The Python package has been yanked due to an incomplete Wheel package. A new version will be released.

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

FitTrackee now allows to add photos to workouts 🖼️ and longer descriptions to equipment.
An Atom feed is also available in addition to the RSS feed on User profile.

**Warning**:
- **Python 3.10** is no longer supported.
- **libmagic** is now required.
- Installation from source code on production now requires Node (see instructions in [documentation](https://docs.fittrackee.org/en/installation/installation.html#from-sources)).
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Features and enhancements

* [#60](https://codeberg.org/FitTrackee/FitTrackee/issues/60) - Display photos related to workouts
* [#1117](https://codeberg.org/FitTrackee/FitTrackee/issues/1117) - allow for longer equipment description
* [#1120](https://codeberg.org/FitTrackee/FitTrackee/issues/1120) - Add Atom feed to user profile

### Translations

* [PR#1115](https://codeberg.org/FitTrackee/FitTrackee/pulls/1115) - Translations update from Hosted Weblate (German)

### Misc

* [#1107](https://codeberg.org/FitTrackee/FitTrackee/issues/1107) - Drop support for Python 3.10
* [PR#1119](https://codeberg.org/FitTrackee/FitTrackee/pulls/1119) - Remove dist directory from repository
* [PR#1122](https://codeberg.org/FitTrackee/FitTrackee/pulls/1122) - Remove documentation directory
* [PR#1127](https://codeberg.org/FitTrackee/FitTrackee/pulls/1127) - update repository URLs and documentation

Thanks to the contributors:
- [@PeterAuer](https://github.com/PeterAuer)


## Version 1.2.2 (2026/04/19)

Adding MIME type checking requires the libmagic C library. If not present, a warning will appear in the application logs and files will be uploaded without mime type verification.  
**Warning**: This library will be mandatory in version 1.3.0.  
**Notes**: Docker images already include libmagic.  

Additionally, if you encounter errors when installing pandas with Python 3.14, a workaround is to install pandas with `--build-constraint` option, see [documentation](https://docs.fittrackee.org/en/troubleshooting/administrator.html#error-when-installing-pandas-using-python-3-14).

### Improvements

* [PR#1105](https://codeberg.org/FitTrackee/FitTrackee/pulls/1105) - Update message displayed after registration when email sending is disabled
* [PR#1110](https://codeberg.org/FitTrackee/FitTrackee/pulls/1110) - Improve file upload

### Bugs Fixed

* [PR#1092](https://codeberg.org/FitTrackee/FitTrackee/pulls/1092) - Display 1st day of month instead of 1st of week in 'This month' chart
* [#1094](https://codeberg.org/FitTrackee/FitTrackee/issues/1094) - [bug] Suunto fit file import
* [PR#1096](https://codeberg.org/FitTrackee/FitTrackee/pulls/1096) - Get product name from .fit file if exists + fix on pause events
* [#1099](https://codeberg.org/FitTrackee/FitTrackee/issues/1099) - After a database restart, the first database transaction fails

### Translations

* [PR#1087](https://codeberg.org/FitTrackee/FitTrackee/pulls/1087) - Translations update from Hosted Weblate (Catalan)
* [PR#1089](https://codeberg.org/FitTrackee/FitTrackee/pulls/1089) - Translations update from Hosted Weblate (German)
* [PR#1091](https://codeberg.org/FitTrackee/FitTrackee/pulls/1091) - Translations update from Hosted Weblate (Croatian)
* [PR#1093](https://codeberg.org/FitTrackee/FitTrackee/pulls/1093) - Translations update from Hosted Weblate (German)
* [PR#1098](https://codeberg.org/FitTrackee/FitTrackee/pulls/1098) - Translations update from Hosted Weblate (Portuguese)
* [PR#1101](https://codeberg.org/FitTrackee/FitTrackee/pulls/1101) - Translations update from Hosted Weblate (Czech)
* [PR#1109](https://codeberg.org/FitTrackee/FitTrackee/pulls/1109) - Translations update from Hosted Weblate (Galician)

Translation status for languages available on the interface:
- Basque: 98%
- Bulgarian: 51%
- Catalan: 33%
- Chinese (Simplified): 96%
- Croatian: 99%
- Czech: 49%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 99%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 93%
- Portuguese: 51%
- Russian: 95%
- Spanish: 68%
- Turkish: 1%

### Misc

* [#1106](https://codeberg.org/FitTrackee/FitTrackee/issues/1106) - pandas installation fails on CI with python 3.14

Thanks to the contributors:
- [@ArnyminerZ](https://github.com/ArnyminerZ)
- [@hyp1989](https://github.com/hyp1989)
- [@iggydev](https://github.com/iggydev)
- [@PeterAuer](https://github.com/PeterAuer)
- [@xmgz](https://github.com/xmgz)
- Guilherme Wilson
- Radek Smid


## Version 1.2.1 (2026/03/20)

### Bugs Fixed

* [PR#1083](https://codeberg.org/FitTrackee/FitTrackee/pulls/1083) - fix misc equipment creation/update when a default item exists + documentation
* [PR#1085](https://codeberg.org/FitTrackee/FitTrackee/pulls/1085) - fix equipment update + other fixes and improvements

### Translations

* [PR#1082](https://codeberg.org/FitTrackee/FitTrackee/pulls/1082) - Translations update from Hosted Weblate (Croatian)
* [PR#1084](https://codeberg.org/FitTrackee/FitTrackee/pulls/1084) - Translations update from Hosted Weblate (Galician)
* [PR#1086](https://codeberg.org/FitTrackee/FitTrackee/pulls/1086) - Translations update from Hosted Weblate (Kabyle)

Translation status for languages available on the interface:
- Basque: 98%
- Bulgarian: 51%
- Catalan: 24%
- Chinese (Simplified): 97%
- Croatian: 99%
- Czech: 46%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 89%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 42%
- Polish: 94%
- Portuguese: 50%
- Russian: 95%
- Spanish: 68%
- Turkish: 1%

Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@xmgz](https://github.com/xmgz)
- ButterflyOfFire


## Version 1.2.0 (2026/03/17)

This version introduces new sports, the ability to add multiple pieces of equipment to workouts, and the option to zoom in on workout charts.

Docker files have been updated to enable logging to stdout. A new environment variable has been added: [`GUNICORN_LOG`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-GUNICORN_LOG).

To prevent errors when sending emails in case Redis is not available, a check on Redis is performed on startup when `EMAIL_URL` is set. If Redis is not available, an error is logged and the application does not start.

**Warning**:
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 
- **Flask-Dramatiq** CLI is no longer available. Please use **Dramatiq** CLI instead, see [documentation](https://docs.fittrackee.org/en/installation/tasks_processing.html).


### Features and enhancements

* [#871](https://codeberg.org/FitTrackee/FitTrackee/issues/871) - [FR] multiple equipments
* [#974](https://codeberg.org/FitTrackee/FitTrackee/issues/974) - Add racket as equipment type
* [PR#1059](https://codeberg.org/FitTrackee/FitTrackee/pulls/1059) - add ability to zoom in on workout charts
* [#1066](https://codeberg.org/FitTrackee/FitTrackee/issues/1066) - New Sport: (Ice) skating

### Bugs Fixed

* [PR#1072](https://codeberg.org/FitTrackee/FitTrackee/pulls/1072) - Fix gpx file generation
* [1076](https://codeberg.org/FitTrackee/FitTrackee/issues/1076) - Gunicorn log to stdout 
* [PR#1079](https://codeberg.org/FitTrackee/FitTrackee/pulls/1079) - Fix and improve tasks processing

### Translations

* [PR#1057](https://codeberg.org/FitTrackee/FitTrackee/pulls/1057) - Translations update from Hosted Weblate (German)
* [PR#1062](https://codeberg.org/FitTrackee/FitTrackee/pulls/1062) - Translations update from Hosted Weblate (Basque and Chinese (Simplified))
* [PR#1068](https://codeberg.org/FitTrackee/FitTrackee/pulls/1068) - Translations update from Hosted Weblate (Dutch)
* [PR#1071](https://codeberg.org/FitTrackee/FitTrackee/pulls/1071) - Translations update from Hosted Weblate (Galician and Italian)
* [PR#1074](https://codeberg.org/FitTrackee/FitTrackee/pulls/1074) - Translations update from Hosted Weblate (Dutch, Galician and Italian)
* [PR#1077](https://codeberg.org/FitTrackee/FitTrackee/pulls/1077) - Translations update from Hosted Weblate (Galician)

Translation status for languages available on the interface:
- Basque: 99%
- Bulgarian: 51%
- Catalan: 25%
- Chinese (Simplified): 97%
- Croatian: 99%
- Czech: 46%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 89%
- Italian: 99%
- Kabyle: 5%
- Norwegian Bokmål: 43%
- Polish: 94%
- Portuguese: 50%
- Russian: 95%
- Spanish: 68%
- Turkish: 1%

### Misc

* [PR#1078](https://codeberg.org/FitTrackee/FitTrackee/pulls/1078) - Remove Flask-dramatiq dependency and update Dramatiq to 2.1.0
* [eedff73](https://codeberg.org/FitTrackee/FitTrackee/commit/eedff73bfb528b1d009b68446abaf2eafb55257f) - Docker - update node version to 24
* [ed32c86](https://codeberg.org/FitTrackee/FitTrackee/commit/ed32c867f21842da983d02cf878a3f7c04f1d601) - update staticmap3 to 0.2.0


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@femoto](https://github.com/femoto)
- [@ildave](https://github.com/ildave)
- [@wetenschaap](https://github.com/wetenschaap)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 1.1.2 (2026/02/08)

### Features and enhancements

* [#1053](https://codeberg.org/FitTrackee/FitTrackee/issues/1053) - Add calories to workouts without a file

### Bugs Fixed

* [PR#1055](https://codeberg.org/FitTrackee/FitTrackee/pulls/1055) - Display speed in chart for sports with pace, when no pace data is available yet
* [70a9095](https://codeberg.org/FitTrackee/FitTrackee/commit/70a909587869ff0bbc0b467bf4bba1832c8f9575) - disable ascent/descent inputs for sports without elevation

### Translations

* [PR#1051](https://codeberg.org/FitTrackee/FitTrackee/pulls/1051) - Translations update from Hosted Weblate (Croatian and Galician)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 52%
- Catalan: 25%
- Chinese (Simplified): 94%
- Croatian: 100%
- Czech: 46%
- Dutch: 95%
- English: 100%
- French: 100%
- Galician: 100%
- German: 90%
- Italian: 96%
- Kabyle: 5%
- Norwegian Bokmål: 43%
- Polish: 94%
- Portuguese: 51%
- Russian: 96%
- Spanish: 68%
- Turkish: 1%

Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@xmgz](https://github.com/xmgz)


## Version 1.1.1 (2026/02/01)

The CLI now allows to refresh workouts without file in order to calculate pace values for sessions created prior to version 1.1.0, see [documentation](https://docs.fittrackee.org/en/cli.html#ftcli-workouts-refresh).

### Bugs Fixed

* [PR#1048](https://codeberg.org/FitTrackee/FitTrackee/pulls/1048) - fix the update and refresh of workouts without file 

from v1.0.7
* [PR#1046](https://codeberg.org/FitTrackee/FitTrackee/pulls/1046) - CLI - add an option to handle workouts for which files are not available 

### Translations

* [PR#1043](https://codeberg.org/FitTrackee/FitTrackee/pulls/1043) - Translations update from Hosted Weblate (Galician)
* [PR#1050](https://codeberg.org/FitTrackee/FitTrackee/pulls/1050) - Translations update from Hosted Weblate (Croatian)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 52%
- Catalan: 25%
- Chinese (Simplified): 94%
- Croatian: 96%
- Czech: 46%
- Dutch: 95%
- English: 100%
- French: 100%
- Galician: 100%
- German: 90%
- Italian: 96%
- Kabyle: 5%
- Norwegian Bokmål: 43%
- Polish: 94%
- Portuguese: 51%
- Russian: 96%
- Spanish: 68%
- Turkish: 1%

Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@xmgz](https://github.com/xmgz)


## Version 1.0.7 (2026/02/01)

If you encountered issues refreshing workouts before installing v1.1.0, due to missing files, you can run the refresh command with the following option: `--on-file-error`, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [PR#1046](https://codeberg.org/FitTrackee/FitTrackee/pulls/1046) - CLI - add an option to handle workouts for which files are not available 


## Version 1.1.0 (2026/01/25)

This version includes pace display, elevation correction from **OpenElevation API** or **Valhalla Elevation API**, and total calories from the file.\
**Notes**: For workouts uploaded prior to the version 1.1.0, they must be refreshed to displayed the new data (via the User Interface or the [Workouts CLI](https://docs.fittrackee.org/en/cli.html#ftcli-workouts-refresh)).

Two environment variables have been added to enable elevation correction: [`OPEN_ELEVATION_API_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-OPEN_ELEVATION_API_URL) and [`VALHALLA_API_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-VALHALLA_API_URL).

A new option has also been added to the Workouts CLI (`--with-elevation`) to allow refreshing workouts without calling Elevation service (which may result in rate limit issues when a large number of workouts are updated). The missing elevations are updated only when `--with-elevation` is provided.

Starting with this version, [`ENABLE_GEOSPATIAL_FEATURES`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_GEOSPATIAL_FEATURES) is no longer used and can be removed. In addition, the `--add-missing-geometry` has also been removed from the Workouts CLI.

Endpoints associated with the gpx file now return the status code `410 Gone`.  
And the `POST` method for the endpoint that allows to modify the sports configuration is deprecated and will be removed in a next version.

**Warning**:
- **PostgreSQL 13** is no longer supported.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 
- This version requires all workouts to be updated before installation.\
  Otherwise, the following error will be displayed:
  ```bash
  $ ftcli db upgrade                                          
  INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
  INFO  [alembic.runtime.migration] Will assume transactional DDL.
  INFO  [alembic.runtime.migration] Running upgrade 141d3978536a -> e63433a1d62e, remove workout_segment.segment_id and workout.gpx
  
  Error:
  Can not run migration, workouts with file and without geometry exist.
  Please downgrade to the previous version of FitTrackee (<1.1.0) and run Workout Refresh CLI with '--add-missing-geometry' option.
  ```
  
**Note**: This release note includes the changes from the beta versions.

### Features and enhancements

* [#302](https://codeberg.org/FitTrackee/FitTrackee/issues/302) - Display pace
* [#701](https://codeberg.org/FitTrackee/FitTrackee/issues/701) - Add altitude correction
* [PR#910](https://codeberg.org/FitTrackee/FitTrackee/pulls/910) - Get elevation from a remote service when missing in the import
* [#976](https://codeberg.org/FitTrackee/FitTrackee/issues/976) - Extract and display the total calories stored in file
* [#1025](https://codeberg.org/FitTrackee/FitTrackee/issues/1025) - Add Whitewater sports \
  **Notes**: For these sports, elevation is displayed, unlike their equivalents on flatwater (see [PR#1018](https://codeberg.org/FitTrackee/FitTrackee/pulls/1018))
* [5ec828e](https://codeberg.org/FitTrackee/FitTrackee/commit/5ec828e21c34fe21371b1d38b4db9f1d477d8818) - refresh workout (with file) on sport change
* [5fa9b6a](https://codeberg.org/FitTrackee/FitTrackee/commit/5fa9b6a9a64b8eb64a11490c435b145a9a68bf5f) - CLI - add option to change sport when refreshing workouts
* [PR#1035](https://codeberg.org/FitTrackee/FitTrackee/pulls/1035) - Minor changes
    * updated the order of the Administration menu
    * updated the translation of the maximum speed calculation strategy in user preferences
* [PR#1040](https://codeberg.org/FitTrackee/FitTrackee/pulls/1040) - Change the default value for chart display preferences

### Bugs Fixed

* [30a71bd](https://codeberg.org/FitTrackee/FitTrackee/commit/30a71bd77963c45c43bceeaf92f71c5af5c13ada) - added missing error message in translations
* [0fe6a8d](https://codeberg.org/FitTrackee/FitTrackee/commit/0fe6a8d09fd075b5a0fbb7bb7f4676d64a6647be) handling of .fit files when the manufacturer value is not a string
* [PR#1031](https://codeberg.org/FitTrackee/FitTrackee/pulls/1031) - minor fixes:
  * fix modal display on error
  * fix stopped speed threshold update when value is invalid
  * fix getting weather when last segment has only one point

Fix on v1.1.0beta3:
* [PR#1042](https://codeberg.org/FitTrackee/FitTrackee/pulls/1042) - Fix statistics display on menu change

### Translations

* [PR#1003](https://codeberg.org/FitTrackee/FitTrackee/pulls/1003) - Translations update from Hosted Weblate (German)
* [PR#1034](https://codeberg.org/FitTrackee/FitTrackee/pulls/1034) - Translations update from Hosted Weblate (Kabyle and Russian)
* [PR#1039](https://codeberg.org/FitTrackee/FitTrackee/pulls/1039) - Init Danish and Swedish translations files
* [PR#1041](https://codeberg.org/FitTrackee/FitTrackee/pulls/1041) - Translations update from Hosted Weblate (Galician)

Translation status for languages available on the interface:
- Basque: 96%
- Bulgarian: 52%
- Catalan: 25%
- Chinese (Simplified): 94%
- Croatian: 96%
- Czech: 46%
- Dutch: 95%
- English: 100%
- French: 100%
- Galician: 96%
- German: 90%
- Italian: 96%
- Kabyle: 5%
- Norwegian Bokmål: 43%
- Polish: 94%
- Portuguese: 51%
- Russian: 96%
- Spanish: 68%
- Turkish: 1%

### Misc

* [#952](https://codeberg.org/FitTrackee/FitTrackee/issues/952) - Remove unnecessary methods following workouts update in v1.0.0
* [#995](https://codeberg.org/FitTrackee/FitTrackee/issues/995) - Drop PostgreSQL13 support

### Documentation

* [PR#1032](https://codeberg.org/FitTrackee/FitTrackee/pulls/1032) - fix(docs): send StandardOutput and StandardError to journal
* [6385ff4](https://codeberg.org/FitTrackee/FitTrackee/commit/6385ff41e2a945e9ab4ed105c39ccc51f0395545) - reorganize and complete the documentation

Thanks to the contributors:
- [@kmorinCL](https://github.com/kmorinCL)
- [@slackline](https://github.com/slackline)
- [@WBT112](https://github.com/WBT112)
- [@xmgz](https://github.com/xmgz)
- ButterflyOfFire
- Eduard

And thanks to the beta-testers for feedback.

## Version 1.1.0b3 (2026/01/21)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Warning**:
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 

### Features and enhancements

* [PR#1035](https://codeberg.org/FitTrackee/FitTrackee/pulls/1035) - Minor changes
    * updated the order of the Administration menu
    * updated the translation of the maximum speed calculation strategy in user preferences
* [PR#1040](https://codeberg.org/FitTrackee/FitTrackee/pulls/1040) - Change the default value for chart display preferences

### Bugs Fixed

* [PR#1033](https://codeberg.org/FitTrackee/FitTrackee/pulls/1033) - fix pace/speed display update for sport preferences

### Misc

* [6385ff4](https://codeberg.org/FitTrackee/FitTrackee/commit/6385ff41e2a945e9ab4ed105c39ccc51f0395545) - reorganize and complete the documentation

Thanks to the beta-testers for feedback.

## Version 1.1.0b2 (2026/01/11)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Features and enhancements

* [#1025](https://codeberg.org/FitTrackee/FitTrackee/issues/1025) - Add Whitewater sports \
  **Notes**: For these sports, elevation is displayed, unlike their equivalents on flatwater (see [PR#1018](https://codeberg.org/FitTrackee/FitTrackee/pulls/1018))
* [5ec828e](https://codeberg.org/FitTrackee/FitTrackee/commit/5ec828e21c34fe21371b1d38b4db9f1d477d8818) - refresh workout (with file) on sport change
* [5fa9b6a](https://codeberg.org/FitTrackee/FitTrackee/commit/5fa9b6a9a64b8eb64a11490c435b145a9a68bf5f) - CLI - add option to change sport when refreshing workouts

### Bugs Fixed

* [PR#1026](https://codeberg.org/FitTrackee/FitTrackee/pulls/1026) - fix elevation service status when URLs are empty strings
* [PR#1027](https://codeberg.org/FitTrackee/FitTrackee/pulls/1027) - fix file upload + add missing translations
  * handling of files containing calories in float format
  * added missing error message in translations
  * handling of .fit files when the manufacturer value is not a string
* [PR#1030](https://codeberg.org/FitTrackee/FitTrackee/pulls/1030) - fix getting elevation with OpenElevation for large files
* [PR#1031](https://codeberg.org/FitTrackee/FitTrackee/pulls/1031) - minor fixes:
  * fix modal display on error
  * fix stopped speed threshold update when value is invalid
  * fix getting weather when last segment has only one point

Thanks to the beta-testers for feedback.


## Version 1.1.0b1 (2026/01/04)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

This version includes pace display, elevation correction from **OpenElevation API** or **Valhalla Elevation API**, and total calories from the file.\
**Notes**: For workouts uploaded prior to the version 1.1.0, they must be refreshed to displayed the new data (via the User Interface or the [Workouts CLI](https://docs.fittrackee.org/en/cli.html#ftcli-workouts-refresh)).

Two environment variables have been added to enable elevation correction: [`OPEN_ELEVATION_API_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-OPEN_ELEVATION_API_URL) and [`VALHALLA_API_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-VALHALLA_API_URL).

A new option has also been added to the Workouts CLI (`--with-elevation`) to allow refreshing workouts without calling Elevation service (which may result in rate limit issues). The missing elevations are updated only when `--with-elevation` is provided.

Starting with this version, [`ENABLE_GEOSPATIAL_FEATURES`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_GEOSPATIAL_FEATURES) is no longer used and can be removed. In addition, the `--add-missing-geometry` has also been removed from the Workouts CLI.

**Warning**:
- **PostgreSQL 13** is no longer supported.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)). 
- This version requires all workouts to be updated before installation.\
  Otherwise, the following error will be displayed:
  ```bash
  $ ftcli db upgrade                                          
  INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
  INFO  [alembic.runtime.migration] Will assume transactional DDL.
  INFO  [alembic.runtime.migration] Running upgrade 141d3978536a -> e63433a1d62e, remove workout_segment.segment_id and workout.gpx
  
  Error:
  Can not run migration, workouts with file and without geometry exist.
  Please downgrade to the previous version of FitTrackee (<1.1.0) and run Workout Refresh CLI with '--add-missing-geometry' option.
  ```

### Features and enhancements

* [#302](https://codeberg.org/FitTrackee/FitTrackee/issues/302) - Display pace
* [#701](https://codeberg.org/FitTrackee/FitTrackee/issues/701) - Add altitude correction
* [PR#910](https://codeberg.org/FitTrackee/FitTrackee/pulls/910) - Get elevation from a remote service when missing in the import
* [#976](https://codeberg.org/FitTrackee/FitTrackee/issues/976) - Extract and display the total calories stored in file

### Misc

* [#952](https://codeberg.org/FitTrackee/FitTrackee/issues/952) - Remove unnecessary methods following workouts update in v1.0.0
* [#995](https://codeberg.org/FitTrackee/FitTrackee/issues/995) - Drop PostgreSQL13 support

Thanks to the contributors:
- [@kmorinCL](https://github.com/kmorinCL)


## Version 1.0.6 (2026/01/04)

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [#1015](https://codeberg.org/FitTrackee/FitTrackee/issues/1015) - Invalid elevation data prevents the file from being uploaded
* [PR#1018](https://codeberg.org/FitTrackee/FitTrackee/pulls/1018) - Do not display elevation for water sports

### Translations

* [#1003](https://codeberg.org/FitTrackee/FitTrackee/issues/1003) - [translations request] Kabyle
* [PR#1020](https://codeberg.org/FitTrackee/FitTrackee/pulls/1020) - Translations update from Hosted Weblate (Kabyle)
* [PR#1022](https://codeberg.org/FitTrackee/FitTrackee/pulls/1022) - Translations update from Hosted Weblate (Polish)

Translation status for languages available on the interface:
- Basque: 100%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 99%
- Kabyle: 2%
- Norwegian Bokmål: 45%
- Polish: 98%
- Portuguese: 53%
- Russian: 97%
- Spanish: 71%
- Turkish: 1%

Thanks to the contributors:
- [@easytigrrr](https://github.com/easytigrrr)
- ButterflyOfFire


## Version 1.0.5 (2025/12/27)

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [PR#1002](https://codeberg.org/FitTrackee/FitTrackee/pulls/1002) - improve logging + minor fixes
* [32a0ca1](https://codeberg.org/FitTrackee/FitTrackee/commit/32a0ca157827e657e82f7fa2e3d0fce955d61de3) - fix buttons when the map is displayed in workouts list
* [97c55d2](https://codeberg.org/FitTrackee/FitTrackee/commit/97c55d2c1124ed1d7303d906a93952a4770581b7) - fix with_geometry value depending on map visibility
* [1663f64](https://codeberg.org/FitTrackee/FitTrackee/commit/1663f6477f61a20abc980ae0c1e45ca19064dd53) - fix language dropdown when map is displayed

### Translations

* [PR#1004](https://codeberg.org/FitTrackee/FitTrackee/pulls/1004) - Init Kabyle translations files
* [PR#1007](https://codeberg.org/FitTrackee/FitTrackee/pulls/1007) - Init Finnish translations files
* [PR#1009](https://codeberg.org/FitTrackee/FitTrackee/pulls/1009) - Init Slovenian translations files

Translation status for languages available on the interface:
- Basque: 100%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 99%
- Norwegian Bokmål: 45%
- Polish: 95%
- Portuguese: 53%
- Russian: 97%
- Spanish: 71%
- Turkish: 1%

### Misc

* [PR#1001](https://codeberg.org/FitTrackee/FitTrackee/pulls/1001) add codespell support (config, workflow to detect/not fix) and make it fix some typos

Thanks to the contributors:
- [@yarikoptic](https://github.com/yarikoptic)


## Version 1.0.4 (2025/12/14)

Among changes, this version introduces some changes regarding environment variables:
- [`APP_LOG`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-APP_LOG) can now be emptied to display only logs on the console,
- [`API_RATE_LIMITS`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-API_RATE_LIMITS) has now longer a default value. It is now possible to disable only API rate limits when Redis is available,
- [`LOG_LEVEL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-LOG_LEVEL) has been added to set **Gunicorn** log level.

For more information on installation see [documentation](https://docs.fittrackee.org/en/installation/index.html).

**Reminder**:
- For now, releases do not follow [semantic versioning](https://semver.org). Any version may contain backward-incompatible changes.

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Features and enhancements

* [PR#994](https://codeberg.org/FitTrackee/FitTrackee/pulls/994) - log_level can be set to gunicorn
* [PR#996](https://codeberg.org/FitTrackee/FitTrackee/pulls/996) - update logging config to display log on the console

### Bugs Fixed

* [#954](https://codeberg.org/FitTrackee/FitTrackee/issues/954) - it should be possible to disable only the API Rate Limit
* [PR#985](https://codeberg.org/FitTrackee/FitTrackee/pulls/985) - fix speeds calculation
* [PR#992](https://codeberg.org/FitTrackee/FitTrackee/pulls/992) - fix application configuration initialization in database
* [PR#998](https://codeberg.org/FitTrackee/FitTrackee/pulls/998) - fix elevation in the Workout chart tooltip

### Translations

* [PR#991](https://codeberg.org/FitTrackee/FitTrackee/pulls/991) - Translations update from Hosted Weblate (German)
* [PR#993](https://codeberg.org/FitTrackee/FitTrackee/pulls/993) - Translations update from Hosted Weblate (Russian)

Translation status:
- Basque: 100%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 99%
- Norwegian Bokmål: 45%
- Polish: 95%
- Portuguese: 53%
- Russian: 97%
- Spanish: 71%
- Turkish: 1%

### Misc

* [PR#984](https://codeberg.org/FitTrackee/FitTrackee/pulls/984) - Add devcontainer support
* [73ffa44](https://codeberg.org/FitTrackee/FitTrackee/commit/73ffa44b18727f8afb00c7058da81ca8d08c4df7) - workflows refactoring on CI

Thanks to the contributors:
- [@galshi](https://github.com/galshi)
- [@hantangantan](https://github.com/hantangantan)
- [@sikmir](https://github.com/sikmir)
- [@s0rau](https://github.com/s0rau)


## Version 1.0.3 (2025/11/05)

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [PR#982](https://codeberg.org/FitTrackee/FitTrackee/pulls/982) - downgrade pandas to 2.3.2 to fix install on RHEL7+

### Translations

* [PR#980](https://codeberg.org/FitTrackee/FitTrackee/pulls/980) - Translations update from Hosted Weblate (German and Croatian)
* [PR#981](https://codeberg.org/FitTrackee/FitTrackee/pulls/981) - Translations update from Hosted Weblate (Basque)
* [PR#983](https://codeberg.org/FitTrackee/FitTrackee/pulls/983) - Translations update from Hosted Weblate (Galician)

Translation status:
- Basque: 100%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 100%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 99%
- Norwegian Bokmål: 45%
- Polish: 95%
- Portuguese: 53%
- Russian: 95%
- Spanish: 71%
- Turkish: 1%

Thanks to the contributors:
- [@bhopmann](https://github.com/bhopmann)
- [@erral](https://github.com/erral)
- [@iggydev](https://github.com/iggydev)
- [@xmgz](https://github.com/xmgz)


## Version 1.0.2 (2025/11/01)

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [PR#969](https://codeberg.org/FitTrackee/FitTrackee/pulls/969) - fix workout creation when the first segment does not contain any points
* [PR#971](https://codeberg.org/FitTrackee/FitTrackee/pulls/971) - fix workout link display on workout segment detail
* [#975](https://codeberg.org/FitTrackee/FitTrackee/issues/975) - fix "Request data export" button display
* [#977](https://codeberg.org/FitTrackee/FitTrackee/issues/977) - error refreshing workouts with KMZ file

### Translations

* [PR#970](https://codeberg.org/FitTrackee/FitTrackee/pulls/970) - Translations update from Hosted Weblate (Italian)
* [PR#972](https://codeberg.org/FitTrackee/FitTrackee/pulls/972) - Translations update from Hosted Weblate (Galician and Italian)

Translation status:
- Basque: 99%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 99%
- Czech: 48%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 88%
- Italian: 99%
- Norwegian Bokmål: 45%
- Polish: 96%
- Portuguese: 53%
- Russian: 96%
- Spanish: 71%
- Turkish: 1%

### Misc

- [0786a57](https://codeberg.org/FitTrackee/FitTrackee/commit/0786a575043c7f7b59a371e3043cb4dce3831126) - remove test code specific to a Python version no longer supported
- [5248e79](https://codeberg.org/FitTrackee/FitTrackee/commit/5248e797894f59ae60e4ba31af879e58904d7111) - update docker jobs on CI


Thanks to the contributors:
- [@ildave](https://github.com/ildave)
- [@xmgz](https://github.com/xmgz)


## Version 1.0.1 (2025/10/22)

**FitTrackee** is now available for Python 3.14.

**Warning**:
- The version 1.1.0 will require all workouts to be updated, see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#workouts-data-update).

### Bugs Fixed

* [PR#963](https://codeberg.org/FitTrackee/FitTrackee/pulls/963) - Add missing KMZ file download

### Translations

* [PR#958](https://codeberg.org/FitTrackee/FitTrackee/pulls/958) - Translations update from Hosted Weblate (Chinese (Simplified Han script))
* [PR#961](https://codeberg.org/FitTrackee/FitTrackee/pulls/961) - Translations update from Hosted Weblate (Basque, Croatian and Norwegian Bokmål)
* [PR#967](https://codeberg.org/FitTrackee/FitTrackee/pulls/967) - Translations update from Hosted Weblate (French, Galician and Italian)
* [PR#968](https://codeberg.org/FitTrackee/FitTrackee/pulls/968) - Translations update from Hosted Weblate (Italian) 

Translation status:
- Basque: 100%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 98%
- Croatian: 100%
- Czech: 48%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 88%
- Italian: 73%
- Norwegian Bokmål: 45%
- Polish: 96%
- Portuguese: 53%
- Russian: 96%
- Spanish: 71%
- Turkish: 1%

### Misc

* [#956](https://codeberg.org/FitTrackee/FitTrackee/issues/956) - Add support for Python 3.14


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@Hawolex](https://github.com/Hawolex)
- [@iggydev](https://github.com/iggydev)
- [@ildave](https://github.com/ildave)
- Poesty Li


## Version 1.0.0 (2025/10/05)

**FitTrackee** now allows you to filter workouts on location and display them on a map.  
To do so, **FitTrackee** requires the installation of **PostGIS** extension on **PostgreSQL** database and the recalculation of all workouts to generate geospatial data.  
You can find the upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#upgrading-to-1-0-x).  
Two new environment variables have been added: [`ENABLE_GEOSPATIAL_FEATURES`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_GEOSPATIAL_FEATURES) and [`NOMINATIM_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-NOMINATIM_URL).

Among other changes and improvements, this version also brings a new sport (Outdoor Padel).

**Warning:**  
- The version 1.1.0 will require all workouts to be updated.
- **Python 3.9** and **PostgreSQL 12** are no longer supported. This version will not yet support **Python 3.14** when it is released.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).

**Note**: This release note includes the changes from the beta versions.

### Features and enhancements

* [#810](https://codeberg.org/FitTrackee/FitTrackee/issues/810) - Store file data in database
* [#812](https://codeberg.org/FitTrackee/FitTrackee/issues/812) - Remove segments with zero distance
* [#918](https://codeberg.org/FitTrackee/FitTrackee/issues/918) - Add filters on location in Workouts List
* [PR#924](https://codeberg.org/FitTrackee/FitTrackee/pulls/924) - Display filtered workouts on map
* [#931](https://codeberg.org/FitTrackee/FitTrackee/issues/931) - New sport: Padel (Outdoor)
* [PR#937](https://codeberg.org/FitTrackee/FitTrackee/pulls/937) - Display workouts on a global map

### Bugs Fixed

* [PR#950](https://codeberg.org/FitTrackee/FitTrackee/pulls/950) - Fix async upload task creation when equipment is provided

### Translations

* [PR#936](https://codeberg.org/FitTrackee/FitTrackee/pulls/936) - Translations update from Hosted Weblate (Czech)
* [PR#944](https://codeberg.org/FitTrackee/FitTrackee/pulls/944) - Translations update from Hosted Weblate (Basque and Russian)
* [PR#947](https://codeberg.org/FitTrackee/FitTrackee/pulls/947) - Translations update from Hosted Weblate (French)
* [PR#948](https://codeberg.org/FitTrackee/FitTrackee/pulls/948) - Translations update from Hosted Weblate (Dutch, Galician and German)

Translation status:
- Basque: 96%
- Bulgarian: 54%
- Catalan: 26%
- Chinese (Simplified): 95%
- Croatian: 96%
- Czech: 48%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 88%
- Italian: 44%
- Norwegian Bokmål: 29%
- Polish: 96%
- Portuguese: 53%
- Russian: 96%
- Spanish: 71%
- Turkish: 1%

### Misc

* [#881](https://codeberg.org/FitTrackee/FitTrackee/issues/881) - Drop support for Python 3.9
* [#911](https://codeberg.org/FitTrackee/FitTrackee/issues/911) - Drop PostgreSQL12 support
* [#929](https://codeberg.org/FitTrackee/FitTrackee/issues/929) - Remove deprecated option --set-admin (Users CLI)
* [PR#934](https://codeberg.org/FitTrackee/FitTrackee/pulls/934) - Client - update type annotations
* [PR#943](https://codeberg.org/FitTrackee/FitTrackee/pulls/943) - update Authlib + test refactoring
* [PR#949](https://codeberg.org/FitTrackee/FitTrackee/pulls/949) - add support for PostgreSQL 18 


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@Fuchs-David](https://github.com/Fuchs-David)
- [@Stephan-P](https://github.com/Stephan-P)
- [@xmgz](https://github.com/xmgz)
- Leo
- Rene Sato


## Version 1.0.0b3 (2025/09/27)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Warning:**  
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).

### Features and enhancements

* [#931](https://codeberg.org/FitTrackee/FitTrackee/issues/931) - New sport: Padel (Outdoor)
* [PR#939](https://codeberg.org/FitTrackee/FitTrackee/pulls/939) - Display location results in the user interface language

### Bugs Fixed

* [PR#938](https://codeberg.org/FitTrackee/FitTrackee/pulls/938) - Fix location selection when clicking on the dropdown

### Misc

* [#929](https://codeberg.org/FitTrackee/FitTrackee/issues/929) - Remove deprecated option --set-admin (Users CLI)
* [PR#943](https://codeberg.org/FitTrackee/FitTrackee/pulls/943) - update Authlib + test refactoring


## Version 1.0.0b2 (2025/09/21)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Warning:**  
- if upgrading from v1.0.0b1, the refresh command (Workout CLI) must be re-executed.
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).

### Features and enhancements

* [PR#930](https://codeberg.org/FitTrackee/FitTrackee/pulls/930) - Client - Add message on location filter
* [PR#932](https://codeberg.org/FitTrackee/FitTrackee/pulls/932) - API - add cache on Nominatim API calls
* [PR#937](https://codeberg.org/FitTrackee/FitTrackee/pulls/937) - Display workouts on a global map

### Misc

* [PR#933](https://codeberg.org/FitTrackee/FitTrackee/pulls/933) - API - `/api/workouts/collection` endpoint improvement
* [PR#934](https://codeberg.org/FitTrackee/FitTrackee/pulls/934) - Client - update type annotations


## Version 1.0.0b1 (2025/09/10)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Warning:**  
This version introduces major changes:
- **FitTrackee** v1+ now requires **PostGIS** extension and additional dependencies, see the upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html#upgrading-to-1-0-x).
- Two new environment variables have been added: [`ENABLE_GEOSPATIAL_FEATURES`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-ENABLE_GEOSPATIAL_FEATURES) and [`NOMINATIM_URL`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-NOMINATIM_URL).
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).

**Notes:** 
- This version drops for support **Python** 3.9 and **PostgreSQL** 12
 
### Features and enhancements

* [#810](https://codeberg.org/FitTrackee/FitTrackee/issues/810) - Store file data in database
* [#812](https://codeberg.org/FitTrackee/FitTrackee/issues/812) - Remove segments with zero distance
* [#918](https://codeberg.org/FitTrackee/FitTrackee/issues/918) - Add filters on location in Workouts List
* [PR#924](https://codeberg.org/FitTrackee/FitTrackee/pulls/924) - Display filtered workouts on map

### Misc

* [#881](https://codeberg.org/FitTrackee/FitTrackee/issues/881) - Drop support for Python 3.9
* [#911](https://codeberg.org/FitTrackee/FitTrackee/issues/911) - Drop PostgreSQL12 support


## Version 0.12.2 (2025/09/07)

### Bugs Fixed

* [#920](https://codeberg.org/FitTrackee/FitTrackee/issues/920) - workout with gaps in heart rate data is not displayed correctly

### Translations

* [PR#916](https://codeberg.org/FitTrackee/FitTrackee/pulls/916) - Translations update from Hosted Weblate (Basque)
* [PR#919](https://codeberg.org/FitTrackee/FitTrackee/pulls/919) - Translations update from Hosted Weblate (Galician)

Translation status:
- Basque: 94%
- Bulgarian: 56%
- Catalan: 27%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 45%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 92%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 100%
- Portuguese: 55%
- Russian: 98%
- Spanish: 74%
- Turkish: 1%


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@xmgz](https://github.com/xmgz)


## Version 0.12.1 (2025/09/03)

### Features and enhancements

* [PR#915](https://codeberg.org/FitTrackee/FitTrackee/pulls/915) - add description to public workouts RSS feed

### Translations

* [PR#914](https://codeberg.org/FitTrackee/FitTrackee/pulls/914) - Translations update from Hosted Weblate (Croatian and Polish)

Translation status:
- Basque: 89%
- Bulgarian: 56%
- Catalan: 27%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 45%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 92%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 100%
- Portuguese: 55%
- Russian: 98%
- Spanish: 74%
- Turkish: 1%


Thanks to the contributors:
- [@easytigrrr](https://github.com/easytigrrr)
- [@iggydev](https://github.com/iggydev)


## Version 0.12.0 (2025/08/31)

This version provides workout data refresh, original file download and a RSS feed for users public workouts.

**Warning:** 
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).

### Features and enhancements

* [#818](https://codeberg.org/FitTrackee/FitTrackee/issues/818) - Being able to download the original track alongside the gpx one
* [#835](https://codeberg.org/FitTrackee/FitTrackee/issues/835) - RSS feed for public workouts
* [PR#900](https://codeberg.org/FitTrackee/FitTrackee/pulls/900) - Refresh workout data

### Bugs Fixed

- [e8e7d1f](https://codeberg.org/FitTrackee/FitTrackee/commit/e8e7d1f267301e110bd03f84e21bb14bca59576e) - fix logging on workout creation error

### Translations

* [PR#901](https://codeberg.org/FitTrackee/FitTrackee/pulls/901) - Translations update from Hosted Weblate (Dutch and Galician)
* [PR#903](https://codeberg.org/FitTrackee/FitTrackee/pulls/903) - Translations update from Hosted Weblate (Dutch)
* [PR#904](https://codeberg.org/FitTrackee/FitTrackee/pulls/904) - Translations update from Hosted Weblate (Chinese (Simplified Han script) and Galician)
* [PR#908](https://codeberg.org/FitTrackee/FitTrackee/pulls/908) - Translations update from Hosted Weblate (Dutch and Galician)

Translation status:
- Basque: 89%
- Bulgarian: 56%
- Catalan: 27%
- Chinese (Simplified): 99%
- Croatian: 99%
- Czech: 45%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 92%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 89%
- Portuguese: 55%
- Russian: 98%
- Spanish: 74%
- Turkish: 1%

### Misc

- [0c5e44b](https://codeberg.org/FitTrackee/FitTrackee/commit/0c5e44bc785566e2d5ca92e2bfa18d32576ccb98) - update fitdecode to 0.11.0

Thanks to the contributors:
- [@Stephan-P](https://github.com/Stephan-P)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 0.11.2 (2025/08/13)

**Note (for docker-compose.yml only):** 

A new environment variable has been added: `HOST_STATICMAP_CACHE_DIR`.  
The other variables have been prefixed to avoid confusion.  
There is no impact if the default values are used (no overriding by environment variables).

More information in the [documentation](https://docs.fittrackee.org/en/installation/index.html#docker-compose).

### Bugs Fixed

* [PR#894](https://codeberg.org/FitTrackee/FitTrackee/pulls/894) - fix margin on left Y-axis to display high elevations
* [PR#897](https://codeberg.org/FitTrackee/FitTrackee/pulls/897) - docker compose - fix directory for StaticMap 3 cache + rename variables

### Translations

* [PR#893](https://codeberg.org/FitTrackee/FitTrackee/pulls/893) - Translations update from Hosted Weblate (Galician)

Translation status:
- Basque: 90%
- Bulgarian: 56%
- Catalan: 25%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 44%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 90%
- Portuguese: 55%
- Russian: 99%
- Spanish: 74%
- Turkish: 1%


Thanks to the contributors:
- [@xmgz](https://github.com/xmgz)


## Version 0.11.1 (2025/07/30)

### Bugs Fixed

* [#882](https://codeberg.org/FitTrackee/FitTrackee/issues/882) - 'record' icon no longer appears in the calendar
* [#885](https://codeberg.org/FitTrackee/FitTrackee/issues/885) - Data discrepancy between file formats
  * **Note**: The fix only applies to next .fit file uploads
* [PR#888](https://codeberg.org/FitTrackee/FitTrackee/pulls/888) - fix heart rate label display in French
* [38ef7a2](https://codeberg.org/FitTrackee/FitTrackee/commit/dd7c8c207fb1089a3973e89c69fd48b0f426f31a) - minor UI fixes
  * add title to buttons on workout detail
  * fix vertical hoverline display when no point

### Translations

* [PR#886](https://codeberg.org/FitTrackee/FitTrackee/pulls/886) - Translations update from Hosted Weblate (Chinese (Simplified Han script) and Dutch)
* [PR#887](https://codeberg.org/FitTrackee/FitTrackee/pulls/887) - Translations update from Hosted Weblate (Croatian)


Translation status:
- Basque: 90%
- Bulgarian: 56%
- Catalan: 25%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 44%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 90%
- Portuguese: 55%
- Russian: 99%
- Spanish: 74%
- Turkish: 1%


Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@Stephan-P](https://github.com/Stephan-P)
- Poesty Li


## Version 0.11.0 (2025/07/23)

This release brings a new sport (Outdoor Tennis), power support for bike-related workouts, new display for workout chart, Garmin device mapping update and several fixes and translation updates.

**Warning:** 
- This release contains database migrations (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).
- The minimum Node version (for development) is now Node 20.

### Features and enhancements

* [#792](https://codeberg.org/FitTrackee/FitTrackee/issues/792) - add support for power
* [#859](https://codeberg.org/FitTrackee/FitTrackee/issues/859) - New sport: Tennis (Outdoor) Tennis activity 
* [PR#861](https://codeberg.org/FitTrackee/FitTrackee/pulls/861) - Add Garmin Edge Explore 2 device
* [PR#872](https://codeberg.org/FitTrackee/FitTrackee/pulls/872) - Update Garmin products mapping
* [PR#874](https://codeberg.org/FitTrackee/FitTrackee/pulls/874) - Add ability to display multiple charts in workout detail


### Bugs Fixed

* [#853](https://codeberg.org/FitTrackee/FitTrackee/issues/853) - docker-compose-dev doesn't work in MacOS because of port issue 
* [#856](https://codeberg.org/FitTrackee/FitTrackee/issues/856) - URL link malformed in comments section 
* [PR#857](https://codeberg.org/FitTrackee/FitTrackee/pulls/857) - fix app config init to prevent multiple rows creation
* [#864](https://codeberg.org/FitTrackee/FitTrackee/issues/864) - Improve handling of out-of-order frames in .fit file (and stop_all bugfix)
* [#868](https://codeberg.org/FitTrackee/FitTrackee/issues/868) - No tiles displayed at max zoom
* [PR#876](https://codeberg.org/FitTrackee/FitTrackee/pulls/876) - Fix statistics chart for ascent/descent when last sport's value is null
* [7cc3606](https://codeberg.org/FitTrackee/FitTrackee/commit/7cc3606213833f4595b57757c1660f0c46b190aa) - get product name only when manufacturer is Garmin
* [fbdad3f](https://codeberg.org/FitTrackee/FitTrackee/commit/fbdad3f51b4af37c4a7dc4d2c19e7f65b8c5bff6) - fix y-axis when workout has no elevation
* [1d6f48c](https://codeberg.org/FitTrackee/FitTrackee/commit/1d6f48cfa1673f69abd7e4dcad6726d9f0f7e38c) - fix heart rate label on chart
* [7f7a225](https://codeberg.org/FitTrackee/FitTrackee/commit/7f7a225fcc280f7e1b5c7c6929347f4ea1e04b1e) - fix a11y issues on map control buttons


### Translations

* [PR#845](https://codeberg.org/FitTrackee/FitTrackee/pulls/845) - Translations update from Hosted Weblate (Galician)
* [PR#849](https://codeberg.org/FitTrackee/FitTrackee/pulls/849) - Translations update from Hosted Weblate (French)
* [PR#851](https://codeberg.org/FitTrackee/FitTrackee/pulls/851) - Translations update from Hosted Weblate (German)
* [PR#858](https://codeberg.org/FitTrackee/FitTrackee/pulls/858) - Translations update from Hosted Weblate (German and Turkish)
* [PR#862](https://codeberg.org/FitTrackee/FitTrackee/pulls/862) - Translations update from Hosted Weblate (Spanish)
* [PR#865](https://codeberg.org/FitTrackee/FitTrackee/pulls/865) - Translations update from Hosted Weblate (Galician)
* [PR#866](https://codeberg.org/FitTrackee/FitTrackee/pulls/866) - Translations update from Hosted Weblate (Spanish)
* [PR#870](https://codeberg.org/FitTrackee/FitTrackee/pulls/870) - Translations update from Hosted Weblate (Russian)
* [PR#873](https://codeberg.org/FitTrackee/FitTrackee/pulls/873) - Translations update from Hosted Weblate (Galician and Russian)
* [PR#878](https://codeberg.org/FitTrackee/FitTrackee/pulls/878) - Translations update from Hosted Weblate (Galician)


Translation status:
- Basque: 90%
- Bulgarian: 56%
- Catalan: 25%
- Chinese (Simplified): 97%
- Croatian: 98%
- Czech: 44%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 93%
- Italian: 46%
- Norwegian Bokmål: 30%
- Polish: 90%
- Portuguese: 55%
- Russian: 99%
- Spanish: 74%
- Turkish: 1%


### Misc

* [PR#863](https://codeberg.org/FitTrackee/FitTrackee/pulls/863) - Update docker-compose-dev.yml
* [ff38d0c](https://codeberg.org/FitTrackee/FitTrackee/commit/ff38d0c4ae70cada709dd05939eba75f7c1253a0) - CI - update node version to 20.x
* [d81afd5](https://codeberg.org/FitTrackee/FitTrackee/commit/d81afd585f8a77cc24eb45a463fd941bd7aa6ba2) - CI - add workflow to check docker images build


Thanks to the contributors:
- [@BorATICI](https://github.com/BorATICI)
- [@juanro49](https://github.com/juanro49)
- [@leafcompost](https://github.com/leafcompost)
- [@Thovi98](https://github.com/Thovi98)
- [@Unargent](https://github.com/Unargent)
- [@Vertux](https://github.com/Vertux)
- [@xmgz](https://github.com/xmgz)
- mrab
- Nikita Epifanov


## Version 0.10.3 (2025/06/18)


### Features and enhancements

* [PR#837](https://codeberg.org/FitTrackee/FitTrackee/pulls/837) - Update Garmin products mapping
* [#838](https://codeberg.org/FitTrackee/FitTrackee/issues/838) - New sport: Standup paddleboarding 
* [#839](https://codeberg.org/FitTrackee/FitTrackee/issues/839) - Segments creation depending on pause events


### Translations

* [PR#828](https://codeberg.org/FitTrackee/FitTrackee/pulls/828) - Translations update from Hosted Weblate (Croatian)
* [PR#831](https://codeberg.org/FitTrackee/FitTrackee/pulls/831) - Translations update from Hosted Weblate (Czech)
* [PR#832](https://codeberg.org/FitTrackee/FitTrackee/pulls/832) - Translations update from Hosted Weblate (Russian)
* [#833](https://codeberg.org/FitTrackee/FitTrackee/issues/833) - [translations request] Turkish 
* [PR#836](https://codeberg.org/FitTrackee/FitTrackee/pulls/836) - Translations update from Hosted Weblate (Galician and Turkish)
* [PR#842](https://codeberg.org/FitTrackee/FitTrackee/pulls/842) - Translations update from Hosted Weblate (Croatian and Galician)


Translation status:
- Basque: 91%
- Bulgarian: 57%
- Catalan: 25%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 45%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 90%
- Italian: 47%
- Norwegian Bokmål: 30%
- Polish: 91%
- Portuguese: 56%
- Russian: 93%
- Spanish: 59%
- Turkish: 1%

Thanks to the contributors:
- [@BorATICI](https://github.com/BorATICI)
- [@iggydev](https://github.com/iggydev)
- [@jmlich](https://github.com/jmlich)
- [@sikmir](https://github.com/sikmir)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.10.2 (2025/05/31)

### Bugs Fixed

* [#823](https://codeberg.org/FitTrackee/FitTrackee/issues/823) - Unable to upload GPX files when cadence value is a float
* [PR#827](https://codeberg.org/FitTrackee/FitTrackee/pulls/827) - Fix hr and cadence values when gpx points contain multiple values in extensions

### Translations

* [PR#822](https://codeberg.org/FitTrackee/FitTrackee/pulls/822) - Translations update from Hosted Weblate (Croatian and Czech)
* [PR#824](https://codeberg.org/FitTrackee/FitTrackee/pulls/824) - Translations update from Hosted Weblate (Galician)
* [PR#826](https://codeberg.org/FitTrackee/FitTrackee/pulls/826) - Translations update from Hosted Weblate (Chinese (Simplified Han script))

Translation status:
- Basque: 92%
- Bulgarian: 57%
- Catalan: 25%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 44%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 99%
- German: 91%
- Italian: 47%
- Norwegian Bokmål: 30%
- Polish: 92%
- Portuguese: 56%
- Russian: 91%
- Spanish: 59%

Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@jmlich](https://github.com/jmlich)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 0.10.1 (2025/05/30)

### Bugs Fixed

* [#819](https://codeberg.org/FitTrackee/FitTrackee/issues/819) - Cadence is displayed in rpm instead of spm

### Translations

* [PR#815](https://codeberg.org/FitTrackee/FitTrackee/pulls/815) - Translations update from Hosted Weblate (French)
* [PR#821](https://codeberg.org/FitTrackee/FitTrackee/pulls/821) - Translations update from Hosted Weblate (Dutch)

Translation status:
- Basque: 92%
- Bulgarian: 57%
- Catalan: 25%
- Chinese (Simplified): 92%
- Croatian: 91%
- Czech: 42%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 92%
- German: 91%
- Italian: 47%
- Norwegian Bokmål: 30%
- Polish: 92%
- Portuguese: 56%
- Russian: 91%
- Spanish: 59%

Thanks to the contributors:
- [@JeroenED](https://github.com/JeroenED)


## Version 0.10.0 (2025/05/29)

In addition to a new language and translation updates, this version brings asynchronous archives upload, support for several file formats and heart rate and cadence display.

2 environment variables are also added: `TASKS_TIME_LIMIT` and `STATICMAP_CACHE_DIR`  (see [documentation](https://docs.fittrackee.org/en/installation/environments_variables.html)).

**Note**: This version also includes the changes from the beta versions.

### Features and enhancements

* [#87](https://codeberg.org/FitTrackee/FitTrackee/issues/87) - Prevent gpx parse error with zip import
* [#89](https://codeberg.org/FitTrackee/FitTrackee/issues/89) - Asynchronous archives upload
* [#122](https://codeberg.org/FitTrackee/FitTrackee/issues/122) - Allow to upload Fit file
* [#143](https://codeberg.org/FitTrackee/FitTrackee/issues/143) - KML/KMZ support
* [#194](https://codeberg.org/FitTrackee/FitTrackee/issues/194) - Rewrite workout file processing [1st part]
* [#529](https://codeberg.org/FitTrackee/FitTrackee/issues/529) - Support import TCX file
* [#642](https://codeberg.org/FitTrackee/FitTrackee/issues/642) - Support Heartrate and cadence
* [PR#801](https://codeberg.org/FitTrackee/FitTrackee/pulls/801) - Display file source in workout data

### Bugs Fixed

Fix on v0.10.0beta2:
* [9f05417](https://codeberg.org/FitTrackee/FitTrackee/commit/9f0541751ae15d6c106e7ba3c7892d9747488fa9) - fix radio label on workout form
* [d46ba03](https://codeberg.org/FitTrackee/FitTrackee/commit/d46ba03803fa8b77606f365830a8429143843481) - store archive in upload directory
* [3827067](https://codeberg.org/FitTrackee/FitTrackee/commit/382706751cbc444b74232f4f405408d729c4c9f7) - fix original file storage

### Translations

* [PR#804](https://codeberg.org/FitTrackee/FitTrackee/pulls/804) - Translations update (Russian)
* [#805](https://codeberg.org/FitTrackee/FitTrackee/issues/805) - [translations request] Catalan
* [PR#808](https://codeberg.org/FitTrackee/FitTrackee/pulls/808) - Translations update (Catalan, Russian)
* [PR#813](https://codeberg.org/FitTrackee/FitTrackee/pulls/813) - Translations update (Translation files cleanup)

Translation status:
- Basque: 92%
- Bulgarian: 57%
- Catalan: 25%
- Chinese (Simplified): 92%
- Croatian: 91%
- Czech: 42%
- Dutch: 92%
- English: 100%
- French: 100%
- Galician: 92%
- German: 91%
- Italian: 47%
- Norwegian Bokmål: 30%
- Polish: 92%
- Portuguese: 56%
- Russian: 91%
- Spanish: 59%


Thanks to the contributors:
- [@ArnyminerZ](https://github.com/ArnyminerZ)
- [@Lemetist](https://github.com/Lemetist)


**Note:** If you upgrade from the v0.9.x, there are migrations to apply (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.10.0b2 (2025/05/24)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Bugs Fixed

* [PR#809](https://codeberg.org/FitTrackee/FitTrackee/pulls/809) - fix python package


## Version 0.10.0b1 (2025/05/24)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

**Note:** This version is not available on PyPI, due to an error when uploading the package.

### Features and enhancements

* [#87](https://codeberg.org/FitTrackee/FitTrackee/issues/87) - Prevent gpx parse error with zip import
* [#89](https://codeberg.org/FitTrackee/FitTrackee/issues/89) - Asynchronous archives upload
* [#122](https://codeberg.org/FitTrackee/FitTrackee/issues/122) - Allow to upload Fit file
* [#143](https://codeberg.org/FitTrackee/FitTrackee/issues/143) - KML/KMZ support
* [#194](https://codeberg.org/FitTrackee/FitTrackee/issues/194) - Rewrite workout file processing [1st part]
* [#529](https://codeberg.org/FitTrackee/FitTrackee/issues/529) - Support import TCX file
* [#642](https://codeberg.org/FitTrackee/FitTrackee/issues/642) - Support Heartrate and cadence
* [PR#801](https://codeberg.org/FitTrackee/FitTrackee/pulls/801) - Display file source in workout data


**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.11 (2025/05/18)

### Translations

* [PR#800](https://codeberg.org/FitTrackee/FitTrackee/pulls/800) - Translations update (Basque, Croatian and Galician)
* [PR#802](https://codeberg.org/FitTrackee/FitTrackee/pulls/802) - Translations update (Dutch and Russian)
* [PR#803](https://codeberg.org/FitTrackee/FitTrackee/pulls/803) - Translations update (Russian)


Translation status:
- Basque: 100%
- Bulgarian: 62%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 46%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 98%
- Italian: 51%
- Norwegian Bokmål: 33%
- Polish: 99%
- Portuguese: 61%
- Russian: 69%
- Spanish: 64%


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@iggydev](https://github.com/iggydev)
- [@JeroenED](https://github.com/JeroenED)
- [@Lemetist](https://github.com/Lemetist)
- [@xmgz](https://github.com/xmgz)


## Version 0.9.10 (2025/05/11)

### Features and enhancements

* [#795](https://codeberg.org/FitTrackee/FitTrackee/issues/795) - New sport: Windsurfing

### Bugs Fixed

* [#793](https://codeberg.org/FitTrackee/FitTrackee/issues/793) - Number-template for duration fields in new workout

### Translations

* [PR#787](https://codeberg.org/FitTrackee/FitTrackee/pulls/787) - Translations update (Galician, Polish)
* [PR#789](https://codeberg.org/FitTrackee/FitTrackee/pulls/789) - Translations update (Dutch)

Translation status:
- Basque: 99%
- Bulgarian: 62%
- Chinese (Simplified): 99%
- Croatian: 99%
- Czech: 46%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 98%
- Italian: 51%
- Norwegian Bokmål: 33%
- Polish: 99%
- Portuguese: 61%
- Russian: 38%
- Spanish: 64%


Thanks to the contributors:
- [@JcMinarro](https://github.com/JcMinarro)
- [@xmgz](https://github.com/xmgz)
- Wiktor Jędrzejczak

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.9 (2025/05/03)

### Bugs Fixed

* [#780](https://codeberg.org/FitTrackee/FitTrackee/issues/780) - y-Axis in monthly statistics on Dashboard not shown properly


### Translations

* [PR#781](https://codeberg.org/FitTrackee/FitTrackee/pulls/781) - Translations update (Croatian)
* [PR#783](https://codeberg.org/FitTrackee/FitTrackee/pulls/783) - Translations update (Dutch)

Translation status:
- Basque: 100%
- Bulgarian: 62%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 46%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 98%
- Italian: 51%
- Norwegian Bokmål: 33%
- Polish: 97%
- Portuguese: 61%
- Russian: 39%
- Spanish: 63%


Thanks to the contributors:
- [@iggydev](https://github.com/iggydev)
- [@JeroenED](https://github.com/JeroenED)


## Version 0.9.8 (2025/04/27)

### Bugs Fixed

* [PR#779](https://codeberg.org/FitTrackee/FitTrackee/pulls/779) - Fix segments navigation when user is not workout owner


### Translations

* [PR#769](https://codeberg.org/FitTrackee/FitTrackee/pulls/769) - Translations update (Chinese (Simplified Han script))
* [PR#770](https://codeberg.org/FitTrackee/FitTrackee/pulls/770) - Translations update (Galician)
* [#773](https://codeberg.org/FitTrackee/FitTrackee/issues/773) - [translations request] Croatian
* [PR#774](https://codeberg.org/FitTrackee/FitTrackee/pulls/774) - Translations update (Basque)

Translation status:
- Basque: 100%
- Bulgarian: 62%
- Chinese (Simplified): 99%
- Croatian: 100%
- Czech: 46%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 98%
- Italian: 51%
- Norwegian Bokmål: 33%
- Polish: 97%
- Portuguese: 61%
- Russian: 39%
- Spanish: 63%


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@iggydev](https://github.com/iggydev)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 0.9.7 (2025/04/20)

### Features and enhancements

* [PR#764](https://codeberg.org/FitTrackee/FitTrackee/pulls/764) - New sport: Halfbike
  * [PR#768](https://codeberg.org/FitTrackee/FitTrackee/pulls/768) - add equipment (bike) to Halfbike workouts
* [PR#767](https://codeberg.org/FitTrackee/FitTrackee/pulls/767) - Add averages in workouts list


### Translations

* [PR#765](https://codeberg.org/FitTrackee/FitTrackee/pulls/765) - Translations update (Dutch)

Translation status:
- Basque: 81%
- Bulgarian: 62%
- Chinese (Simplified): 98%
- Czech: 46%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 98%
- German: 98%
- Italian: 51%
- Norwegian Bokmål: 33%
- Polish: 97%
- Portuguese: 61%
- Russian: 39%
- Spanish: 63%


Thanks to the contributors:
- [@astridx](https://github.com/astridx)
- [@JeroenED](https://github.com/JeroenED)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.6 (2025/04/16)

### Translations

* [PR#762](https://codeberg.org/FitTrackee/FitTrackee/pulls/762) - Init Bengali translations files
* [PR#763](https://codeberg.org/FitTrackee/FitTrackee/pulls/763) - Translations update (German)

Translation status:
- Basque: 82%
- Bulgarian: 63%
- Chinese (Simplified): 100%
- Czech: 46%
- Dutch: 63%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 52%
- Norwegian Bokmål: 33%
- Polish: 98%
- Portuguese: 62%
- Russian: 39%
- Spanish: 63%

### Misc

* [2bc97bd](https://codeberg.org/FitTrackee/FitTrackee/commit/2bc97bda644197dce5ccac9048889321209f84ac) - CI - run coverage only on one test job


Thanks to the contributors:
- [@astridx](https://github.com/astridx)
- [@frankzimper](https://github.com/frankzimper)


## Version 0.9.5 (2025/04/06)

### Bugs Fixed

* [#751](https://codeberg.org/FitTrackee/FitTrackee/issues/751) - Time in Analysis is not correct in overlay modal
* [#753](https://codeberg.org/FitTrackee/FitTrackee/issues/753) - the checkbox "start elevation axis at zero" has no effect
* [PR#757](https://codeberg.org/FitTrackee/FitTrackee/pulls/757) - Fix tasks queue running on Python 3.13  
  **Note**: It is now possible to use Dramatiq CLI directly to run task queue workers, see [documentation](https://docs.fittrackee.org/en/installation/index.html).
  A new environment (`DRAMATIQ_LOG`) variable has also been added.
* [PR#760](https://codeberg.org/FitTrackee/FitTrackee/pulls/760) - Fix docker files
* [1f8ca78](https://codeberg.org/FitTrackee/FitTrackee/commit/1f8ca78b82e3b0d91c176a3628bcffeae99e306b) - delete all temporary files when exporting user data export

### Translations

* [PR#745](https://codeberg.org/FitTrackee/FitTrackee/pulls/745) - Translations update (Galician)
* [PR#749](https://codeberg.org/FitTrackee/FitTrackee/pulls/749) - Translations update (Chinese (Simplified Han script))
* [PR#750](https://codeberg.org/FitTrackee/FitTrackee/pulls/750) - Translations update (German)
* [PR#752](https://codeberg.org/FitTrackee/FitTrackee/pulls/752) - Translations update (Galician)
* [PR#756](https://codeberg.org/FitTrackee/FitTrackee/pulls/756) - Translations update (Galician)

Translation status:
- Basque: 82%
- Bulgarian: 63%
- Chinese (Simplified): 100%
- Czech: 46%
- Dutch: 63%
- English: 100%
- French: 100%
- Galician: 100%
- German: 86%
- Italian: 52%
- Norwegian Bokmål: 33%
- Polish: 98%
- Portuguese: 62%
- Russian: 39%
- Spanish: 63%

### Misc

* [PR#746](https://codeberg.org/FitTrackee/FitTrackee/pulls/746) - email tasks refactoring


Thanks to the contributors:
- [@glggr](https://github.com/glggr)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 0.9.4 (2025/03/26)

### Features and enhancements

* [#117](https://codeberg.org/FitTrackee/FitTrackee/issues/117) - Total data of filtered workouts
* [PR#736](https://codeberg.org/FitTrackee/FitTrackee/pulls/736) - Display date with browser settings when user is unlogged
* [PR#737](https://codeberg.org/FitTrackee/FitTrackee/pulls/737) - Register user with time zone detected from browser

### Bugs Fixed

* [#731](https://codeberg.org/FitTrackee/FitTrackee/issues/731) - date format inconsistency in statistics
* [#739](https://codeberg.org/FitTrackee/FitTrackee/issues/739) - total duration displayed on the dashboard is incorrect

### Translations

* [PR#732](https://codeberg.org/FitTrackee/FitTrackee/pulls/732) - Translations update (Basque, Galician)
* [PR#734](https://codeberg.org/FitTrackee/FitTrackee/pulls/734) - Translations update (Basque)
* [PR#735](https://codeberg.org/FitTrackee/FitTrackee/pulls/735) - Translations update (Chinese (Simplified Han script))
* [PR#738](https://codeberg.org/FitTrackee/FitTrackee/pulls/738) - Translations update (Galician, German)
* [PR#740](https://codeberg.org/FitTrackee/FitTrackee/pulls/740) - Translations update (Basque)

Translation status:
- Basque: 82%
- Bulgarian: 63%
- Chinese (Simplified): 98%
- Czech: 46%
- Dutch: 63%
- English: 100%
- French: 100%
- Galician: 99%
- German: 85%
- Italian: 52%
- Norwegian Bokmål: 33%
- Polish: 98%
- Portuguese: 62%
- Russian: 39%
- Spanish: 63%

Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@Medformatik](https://github.com/Medformatik)
- [@xmgz](https://github.com/xmgz)
- Poesty Li


## Version 0.9.3 (2025/03/15)

### Features and enhancements

* [#714](https://codeberg.org/FitTrackee/FitTrackee/issues/714) - New sports: Kayaking and Canoeing
* [PR#719](https://codeberg.org/FitTrackee/FitTrackee/pulls/719) - Filter workouts according to visibility in workout list
* [#722](https://codeberg.org/FitTrackee/FitTrackee/issues/722) - Statistics per day

### Bugs Fixed

* [PR#725](https://codeberg.org/FitTrackee/FitTrackee/pulls/725) - Workout files upload fixes, including:
  * [#716](https://codeberg.org/FitTrackee/FitTrackee/issues/716) - Trouble importing tracks
  * [#720](https://codeberg.org/FitTrackee/FitTrackee/issues/720) - Increase WORKER TIMEOUT
* [PR#728](https://codeberg.org/FitTrackee/FitTrackee/pulls/728) - fixed docker-compose.yml

### Translations

* [PR#713](https://codeberg.org/FitTrackee/FitTrackee/pulls/713) - Translations update (Basque, German)
* [PR#721](https://codeberg.org/FitTrackee/FitTrackee/pulls/721) - Translations update (Chinese (Simplified Han script), Galicien, German)
* [PR#726](https://codeberg.org/FitTrackee/FitTrackee/pulls/726) - Translations update (German)
* [PR#729](https://codeberg.org/FitTrackee/FitTrackee/pulls/729) - Translations update (Galician)

Translation status:
- Basque: 81%
- Bulgarian: 63%
- Chinese (Simplified): 99%
- Czech: 46%
- Dutch: 64%
- English: 100%
- French: 100%
- Galician: 99%
- German: 85%
- Italian: 52%
- Norwegian Bokmål: 34%
- Polish: 99%
- Portuguese: 62%
- Russian: 39%
- Spanish: 64%

### Misc

* [PR#717](https://codeberg.org/FitTrackee/FitTrackee/pulls/717) - Adds YAML bug report template

Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@LordSexy](https://github.com/LordSexy)
- [@mbw83](https://github.com/mbw83)
- [@oliver-pifferi](https://github.com/oliver-pifferi)
- [@slackline](https://github.com/slackline)
- [@Von-Birne](https://github.com/Von-Birne)
- [@xmgz](https://github.com/xmgz)
- Poesty Li

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.2 (2025/02/12)

### Translations

* [PR#711](https://codeberg.org/FitTrackee/FitTrackee/pulls/711) - Translations update (Chinese (Simplified Han script))
* [PR#712](https://codeberg.org/FitTrackee/FitTrackee/pulls/712) - Translations update (Polish, Basque)

Translation status:
- Basque: 73%
- Bulgarian: 64%
- Chinese (Simplified): 100%
- Czech: 47%
- Dutch: 64%
- English: 100%
- French: 100%
- Galician: 100%
- German: 76%
- Italian: 53%
- Norwegian Bokmål: 34%
- Polish: 100%
- Portuguese: 63%
- Russian: 40%
- Spanish: 64%

### Misc

* [2612cd9](https://codeberg.org/FitTrackee/FitTrackee/commit/2612cd9e4aa747036b79ed4a8492d0f7fea60c80) - fix Dockerfile used for development

Thanks to the contributors:
- [@erral](https://github.com/erral)
- Poesty Li
- Wiktor Jędrzejczak


## Version 0.9.1 (2025/02/02)

**Note**: The minimum version for Python is now 3.9.2.

### Features and enhancements

* [PR#709](https://codeberg.org/FitTrackee/FitTrackee/pulls/709) - Display equipment in workout detail for other users depending on visibility

### Bugs Fixed

* [#708](https://codeberg.org/FitTrackee/FitTrackee/issues/708) - Cannot add/update equipment description 
* [PR#707](https://codeberg.org/FitTrackee/FitTrackee/pulls/707) - Display user workouts only on user profile

### Translations

* [PR#700](https://codeberg.org/FitTrackee/FitTrackee/pulls/700) - Translations update (Chinese (Simplified Han script))
* [PR#702](https://codeberg.org/FitTrackee/FitTrackee/pulls/702) - Translations update (German, Chinese (Simplified Han script))
* [PR#705](https://codeberg.org/FitTrackee/FitTrackee/pulls/705) - Translations update (Polish)

Translation status:
- Basque: 72%
- Bulgarian: 64%
- Chinese (Simplified): 100%
- Czech: 47%
- Dutch: 64%
- English: 100%
- French: 100%
- Galician: 100%
- German: 76%
- Italian: 53%
- Norwegian Bokmål: 34%
- Polish: 88%
- Portuguese: 63%
- Russian: 40%
- Spanish: 64%

### Misc

* [#355](https://codeberg.org/FitTrackee/FitTrackee/issues/355) - Update SQLAlchemy to 2.x
* [#685](https://codeberg.org/FitTrackee/FitTrackee/issues/599) - replace deprecated datetime.utcnow()
* [b224e17](https://codeberg.org/FitTrackee/FitTrackee/commit/b224e171c750dcfc3ca9c03068f91e21dd7eb189) - tools - update ruff config

Thanks to the contributors:
- [@oliver-pifferi](https://github.com/oliver-pifferi)
- Poesty Li
- Wiktor Jędrzejczak

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.0 (2025/01/18)

**FitTrackee** now allows you to follow other users, view their workouts according to the level of visibility and interact with them.

The default privacy policy has been updated, as well as the link to the documentation.

**Note**: This version also includes the changes from the beta versions.

### Features and enhancements

* [#16](https://codeberg.org/FitTrackee/FitTrackee/issues/16) - Add social features [1st part]
  * [#125](https://codeberg.org/FitTrackee/FitTrackee/issues/125) - Add followers/following and visibility levels
  * [#296](https://codeberg.org/FitTrackee/FitTrackee/issues/296) - Add comments
  * [#298](https://codeberg.org/FitTrackee/FitTrackee/issues/298) - Add likes
  * [#299](https://codeberg.org/FitTrackee/FitTrackee/issues/299) - UI notifications
  * [#381](https://codeberg.org/FitTrackee/FitTrackee/issues/381) - Block a user to hide unwanted content
  * [#382](https://codeberg.org/FitTrackee/FitTrackee/issues/382) - Moderation tools
  * [#655](https://codeberg.org/FitTrackee/FitTrackee/issues/655) - Add moderator and owner roles
  * [PR#666](https://codeberg.org/FitTrackee/FitTrackee/pulls/666) - Display last 5 workouts in user profile
* [PR#675](https://codeberg.org/FitTrackee/FitTrackee/pulls/675) - CLI - create user with provided role
* [#691](https://codeberg.org/FitTrackee/FitTrackee/issues/691) Support Markdown syntax in description and notes 

### Bugs Fixed

* [#664](https://codeberg.org/FitTrackee/FitTrackee/issues/664) - privacy policy validation is not displayed
* [#682](https://codeberg.org/FitTrackee/FitTrackee/issues/682) - Monthly statistics are incorrect
* [#683](https://codeberg.org/FitTrackee/FitTrackee/issues/683) - User time zone is not taken into account in statistics
* [#680](https://codeberg.org/FitTrackee/FitTrackee/issues/680) - accessibility and style fixes

### Translations

* [PR#688](https://codeberg.org/FitTrackee/FitTrackee/pulls/688) - Translations update (Basque, Galician)
* [PR#690](https://codeberg.org/FitTrackee/FitTrackee/pulls/690) - Translations update (English, French, Basque, Galician)
* [PR#692](https://codeberg.org/FitTrackee/FitTrackee/pulls/692) - Translations update (French)
* [PR#695](https://codeberg.org/FitTrackee/FitTrackee/pulls/695) - Translations update (Chinese)
* [PR#696](https://codeberg.org/FitTrackee/FitTrackee/pulls/696) - Translations update (Galician)
* [#697](https://codeberg.org/FitTrackee/FitTrackee/issues/697) - [translations request] Chinese (Simplified Han script) (zh_Hans) 

Translation status:
- Basque: 72%
- Bulgarian: 64%
- Chinese (Simplified): 48%
- Czech: 47%
- Dutch: 64%
- English: 100%
- French: 100%
- Galician: 100%
- German: 64%
- Italian: 53%
- Norwegian Bokmål: 34%
- Polish: 64%
- Portuguese: 63%
- Russian: 64%
- Spanish: 64%

### Misc

* [PR#685](https://codeberg.org/FitTrackee/FitTrackee/pulls/685) - Update link to documentation

Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@xmgz](https://github.com/xmgz)
- Poesty Li

**Note:** If you upgrade from the v0.8.x, there are migrations to apply (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.0b6 (2025/01/05)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.


### Features and enhancements

* [PR#677](https://codeberg.org/FitTrackee/FitTrackee/pulls/677) - Add notification preferences
* [PR#678](https://codeberg.org/FitTrackee/FitTrackee/pulls/678) - Display users who like comment/workout

### Bugs Fixed

* [d743abf](https://codeberg.org/FitTrackee/FitTrackee/commit/d743abf0e59a3c7cc1e11adbd9c8d0214d0c7da7) - display missing errors in user profile


**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.0b5 (2024/12/30)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.


### Features and enhancements

* [PR#675](https://codeberg.org/FitTrackee/FitTrackee/pulls/675) - CLI - create user with provided role

### Bugs Fixed

* [PR#671](https://codeberg.org/FitTrackee/FitTrackee/pulls/671) - Fix sport icon when unauthenticated user displays user profile
* [PR#674](https://codeberg.org/FitTrackee/FitTrackee/pulls/674) - Fix display of privacy policy message with privacy extension
* [2e9f9d](https://codeberg.org/FitTrackee/FitTrackee/commit/2e9f9d69eb38d5f310236944d45b4b60d8faff20) - fix translations
* [edc677](https://codeberg.org/FitTrackee/FitTrackee/commit/edc6776c922925746762f7ac76c267feda7cde2f) - Fix notification icons

### Misc

* [174240](https://codeberg.org/FitTrackee/FitTrackee/commit/174240f1d9dc702d4346c85e6add4022af2a88c6) - add tags input to docker image build job


## Version 0.8.13 (2024/12/29)

### Translations

* [PR#667](https://codeberg.org/FitTrackee/FitTrackee/pulls/667) - Translations update (Galician)

Translation status:
- Basque: 100%
- Bulgarian: 98%
- Czech: 72%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 81%
- Norwegian Bokmål: 52%
- Polish: 100%
- Portuguese: 97%
- Russian: 62%
- Spanish: 100%

### Misc

* [#126](https://codeberg.org/FitTrackee/FitTrackee/issues/126) - Docker's Container on docker hub
* [PR#673](https://codeberg.org/FitTrackee/FitTrackee/pulls/673) - Publish package on PyPI using GitHub Actions workflow


Thanks to the contributors:
- [@DavidHenryThoreau](https://github.com/DavidHenryThoreau)
- [@xmgz](https://github.com/xmgz)


## Version 0.9.0b4 (2024/12/23)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Features and enhancements

* [PR#666](https://codeberg.org/FitTrackee/FitTrackee/pulls/666) - Display last 5 workouts in user detail
* [#668](https://codeberg.org/FitTrackee/FitTrackee/issues/668) - add analysis visibility
* [PR#67](https://codeberg.org/FitTrackee/FitTrackee/pulls/670) - create notification when follow request is approved

### Bugs Fixed

* [#664](https://codeberg.org/FitTrackee/FitTrackee/issues/664) - privacy policy validation is not displayed

### Translations

* [PR#667](https://codeberg.org/FitTrackee/FitTrackee/pulls/667) - Translations update (Galician)

Thanks to the contributors:
- [@xmgz](https://github.com/xmgz)


**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.0b3 (2024/12/18)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Features and enhancements

* [#660](https://codeberg.org/FitTrackee/FitTrackee/issues/660) - mark notification as read on click on workout/comment/...

### Bugs Fixed

* [PR#659](https://codeberg.org/FitTrackee/FitTrackee/pulls/659) - API - get workouts list with equipment
* [PR#662](https://codeberg.org/FitTrackee/FitTrackee/pulls/662) - Minor fixes and improvements

### Misc

* [189071](https://codeberg.org/FitTrackee/FitTrackee/commit/189071a949ef7cb0c01e8dedcb267af742daefa4) - use uuid instead of id for notifications


**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.9.0b2 (2024/12/14)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Bugs Fixed

* [#657](https://codeberg.org/FitTrackee/FitTrackee/issues/657) - can not display next workouts in timeline


## Version 0.9.0b1 (2024/12/14)

**This is a pre-release. Don't install this version in production, you may not be able to safely downgrade to a stable version.**  
If you find bugs, please report them.

### Features and enhancements

* [#16](https://codeberg.org/FitTrackee/FitTrackee/issues/16) - Add social features [1st part]
  * [#125](https://codeberg.org/FitTrackee/FitTrackee/issues/125) - Add followers/following and visibility levels
  * [#296](https://codeberg.org/FitTrackee/FitTrackee/issues/296) - Add comments
  * [#298](https://codeberg.org/FitTrackee/FitTrackee/issues/298) - Add likes
  * [#299](https://codeberg.org/FitTrackee/FitTrackee/issues/299) - UI notifications
  * [#381](https://codeberg.org/FitTrackee/FitTrackee/issues/381) - Block a user to hide unwanted content
  * [#382](https://codeberg.org/FitTrackee/FitTrackee/issues/382) - Moderation tools
  * [#655](https://codeberg.org/FitTrackee/FitTrackee/issues/655) - Add moderator and owner roles

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))

## Version 0.8.12 (2024/11/17)

### Bugs Fixed

* [#652](https://codeberg.org/FitTrackee/FitTrackee/issues/652) - User can not login on new installation

### Misc

* [PR#651](https://codeberg.org/FitTrackee/FitTrackee/pulls/651) - Tests - add databases to parallelize more tests



## Version 0.8.11 (2024/10/30)

**FitTrackee** is now available for Python 3.13.
Python 3.8 is no longer supported, the minimum version is now Python 3.9.

### Translations

* [PR#640](https://codeberg.org/FitTrackee/FitTrackee/pulls/640) - Translations update (Basque)
* [PR#645](https://codeberg.org/FitTrackee/FitTrackee/pulls/645) - Translations update (Russian, Polish)

Translation status:
- Basque: 100%
- Bulgarian: 98%
- Czech: 72%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 81%
- Norwegian Bokmål: 52%
- Polish: 100%
- Portuguese: 97%
- Russian: 62%
- Spanish: 100%

### Misc

* [#455](https://codeberg.org/FitTrackee/FitTrackee/issues/455) - Drop support for Python 3.8
* [#639](https://codeberg.org/FitTrackee/FitTrackee/issues/639) - Add support for Python 3.13


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@sikmir](https://github.com/sikmir)
- Mariuz


## Version 0.8.10 (2024/10/09)

### Features and enhancements

* [PR#635](https://codeberg.org/FitTrackee/FitTrackee/pulls/635) - Add ability to replace gpx title when adding a workout
* [PR#636](https://codeberg.org/FitTrackee/FitTrackee/pulls/636) - Get description from gpx file if present 

### Translations

* [#629](https://codeberg.org/FitTrackee/FitTrackee/issues/629) - [Translation Request] Russian
* [PR#633](https://codeberg.org/FitTrackee/FitTrackee/pulls/633) - Translations update (Russian, Dutch, Italian, Galician)
* [PR#637](https://codeberg.org/FitTrackee/FitTrackee/pulls/637) - Translations update (Spanish, Russian, German and Galician)

Translation status:
- Basque: 99%
- Bulgarian: 98%
- Czech: 72%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 81%
- Norwegian Bokmål: 52%
- Polish: 98%
- Portuguese: 97%
- Russian: 61%
- Spanish: 100%

### Misc

* [PR#634](https://codeberg.org/FitTrackee/FitTrackee/pulls/634) - CI - add PostgreSQL 17


Thanks to the contributors:
- [@boosterl](https://github.com/boosterl)
- [@gallegonovato](https://github.com/gallegonovato)
- [@qwerty287](https://github.com/qwerty287)
- [@Shura0](https://github.com/Shura0)
- [@sikmir](https://github.com/sikmir)
- [@xmgz](https://github.com/xmgz)


## Version 0.8.9 (2024/09/21)

This release introduces a new field: the workout description.  
This field is longer than the "Notes" field and will have the same visibility as the workout in a next version (see [#125](https://codeberg.org/FitTrackee/FitTrackee/issues/125)). The "Notes" field will remain private.

### Features and enhancements

* [#610](https://codeberg.org/FitTrackee/FitTrackee/issues/610) - Add a description field to workout

### Bugs Fixed

* [#621](https://codeberg.org/FitTrackee/FitTrackee/issues/621) - email username may contain special characters
* [#622](https://codeberg.org/FitTrackee/FitTrackee/issues/622) - Fix email sending by adding 'Message-ID'

### Translations

* [PR#616](https://codeberg.org/FitTrackee/FitTrackee/pulls/616) - Translations update (Dutch)
* [PR#617](https://codeberg.org/FitTrackee/FitTrackee/pulls/617) - Translations update (Italian)
* [PR#618](https://codeberg.org/FitTrackee/FitTrackee/pulls/618) - Translations update (Polish)
* [PR#620](https://codeberg.org/FitTrackee/FitTrackee/pulls/620) - Translations update (Polish)
* [PR#624](https://codeberg.org/FitTrackee/FitTrackee/pulls/624) - Translations update (Spanish)
* [PR#625](https://codeberg.org/FitTrackee/FitTrackee/pulls/625) - Translations update (Galician and Basque)
* [PR#626](https://codeberg.org/FitTrackee/FitTrackee/pulls/626) - Translations update (German)
* [PR#631](https://codeberg.org/FitTrackee/FitTrackee/pulls/631) - Translations update (Basque)

Translation status:
- Basque: 100%
- Bulgarian: 99%
- Czech: 72%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 82%
- Norwegian Bokmål: 52%
- Polish: 99%
- Portuguese: 97%
- Spanish: 100%

### Misc

* [PR#628](https://codeberg.org/FitTrackee/FitTrackee/pulls/628) - Replace markdown library


Thanks to the contributors:
- [@boosterl](https://github.com/boosterl)
- [@byakurau](https://github.com/byakurau)
- [@dotlambda](https://github.com/dotlambda)
- [@erral](https://github.com/erral)
- [@gallegonovato](https://github.com/gallegonovato)
- [@qwerty287](https://github.com/qwerty287)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.8.8 (2024/09/01)

**FitTrackee** is now available in Bulgarian.

### Bugs Fixed

* [#614](https://codeberg.org/FitTrackee/FitTrackee/issues/614) - Labels are not translated on workouts average chart

### Translations

* [PR#607](https://codeberg.org/FitTrackee/FitTrackee/pulls/607) - Translations update (German)
* [#608](https://codeberg.org/FitTrackee/FitTrackee/issues/608) - [translations request] Bulgarian
* [PR#609](https://codeberg.org/FitTrackee/FitTrackee/pulls/609) - Translations update (Galician and Spanish)
* [PR#612](https://codeberg.org/FitTrackee/FitTrackee/pulls/612) - Translations update (Bulgarian and Czech)

 
Translation status:
- Basque: 99%
- Bulgarian: 100%
- Czech: 73%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 82%
- Norwegian Bokmål: 52%
- Polish: 91%
- Portuguese: 98%
- Spanish: 100%


Thanks to the contributors:
- [@gallegonovato](https://github.com/gallegonovato)
- [@jmlich](https://github.com/jmlich)
- [@mara21](https://github.com/mara21)
- [@qwerty287](https://github.com/qwerty287)
- [@xmgz](https://github.com/xmgz)


## Version 0.8.7 (2024/08/25)

### Features and enhancements

* [#604](https://codeberg.org/FitTrackee/FitTrackee/issues/604) - New sport: Swimrun

### Bugs Fixed

* [PR#598](https://codeberg.org/FitTrackee/FitTrackee/pulls/598) - CLI - fix limit for user data export cleanup

### Translations

* [PR#600](https://codeberg.org/FitTrackee/FitTrackee/pulls/600) - Translations update (Galician)
* [PR#603](https://codeberg.org/FitTrackee/FitTrackee/pulls/603) - Translations update (Basque)

 
Translation status:
- Basque: 99%
- Czech: 72%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 98%
- Italian: 82%
- Norwegian Bokmål: 52%
- Polish: 91%
- Portuguese: 98%
- Spanish: 99%


Thanks to the contributors:
- [@erral](https://github.com/erral)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.8.6 (2024/08/03)

### Translations

* [PR#590](https://codeberg.org/FitTrackee/FitTrackee/pulls/590) - Translations update (Italian)
* [PR#591](https://codeberg.org/FitTrackee/FitTrackee/pulls/591) - Translations update (Galician)
* [PR#592](https://codeberg.org/FitTrackee/FitTrackee/pulls/592) - Translations update (German, Dutch)
* [PR#593](https://codeberg.org/FitTrackee/FitTrackee/pulls/593) - Translations update (German)
* [fb10602](https://codeberg.org/FitTrackee/FitTrackee/commit/fb10602c47c426c432f528a1ecaf0b2dd4759e93) - update and fix translations
 
Translation status:
- Basque: 98%
- Czech: 73%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 99%
- Italian: 82%
- Norwegian Bokmål: 52%
- Polish: 92%
- Portuguese: 98%
- Spanish: 100%

### Misc

* [PR#595](https://codeberg.org/FitTrackee/FitTrackee/pulls/595) - CI - speed up tests


Thanks to the contributors:
- [@ConfusedAlex](https://github.com/ConfusedAlex)
- [@lukasitaly](https://github.com/lukasitaly)
- [@simontb](https://github.com/simontb)
- [@slothje](https://github.com/slothje)
- [@xmgz](https://github.com/xmgz)


## Version 0.8.5 (2024/06/29)

### Features and enhancements

* [#566](https://codeberg.org/FitTrackee/FitTrackee/issues/566) - [Feature] Improved statistics section with average calculation
* [PR#575](https://codeberg.org/FitTrackee/FitTrackee/pulls/575) - Add page to display sport statistics
* [PR#587](https://codeberg.org/FitTrackee/FitTrackee/pulls/587) - Improve user forms

### Bugs Fixed

* [PR#588](https://codeberg.org/FitTrackee/FitTrackee/pulls/588) - Fix click on workout chart checkbox labels

### Translations

* [PR#564](https://codeberg.org/FitTrackee/FitTrackee/pulls/564) - Translations update (Dutch)
* [PR#565](https://codeberg.org/FitTrackee/FitTrackee/pulls/565) - Translations update (Polish)
* [PR#571](https://codeberg.org/FitTrackee/FitTrackee/pulls/571) - Translations update (Galician, Spanish)
* [PR#582](https://codeberg.org/FitTrackee/FitTrackee/pulls/582) - Translations update (Galician, Spanish)
 
Translation status:
- Basque: 98%
- Czech: 73%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 98%
- Italian: 73%
- Norwegian Bokmål: 52%
- Polish: 92%
- Portuguese: 98%
- Spanish: 100%

### Misc

* [PR#583](https://codeberg.org/FitTrackee/FitTrackee/pulls/583) - Simplify docker deployment


Thanks to the contributors:
- [@byakurau](https://github.com/byakurau)
- [@gallegonovato](https://github.com/gallegonovato)
- [@jderuiter](https://github.com/jderuiter)
- [@pluja](https://github.com/pluja)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.8.4 (2024/05/22)

**FitTrackee** is now available in Portuguese.

### Features and enhancements

* [f2aec30](https://codeberg.org/FitTrackee/FitTrackee/commit/f2aec301e18bdf0ae506db6eb013f76d5c99eff1) - add password strength estimation for Czech
* [#563](https://codeberg.org/FitTrackee/FitTrackee/issues/563) - CLI - init language preference on user creation

### Translations

* [#550](https://codeberg.org/FitTrackee/FitTrackee/issues/550) - Typo: par page instead of per page
* [PR#551](https://codeberg.org/FitTrackee/FitTrackee/pulls/551) - Translations update (Czech)
* [PR#555](https://codeberg.org/FitTrackee/FitTrackee/pulls/555) - Translations update (Czech)
* [#558](https://codeberg.org/FitTrackee/FitTrackee/issues/558) - [translations request] Portuguese
 
Translation status:
- Basque: 100%
- Czech: 74%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 74%
- Norwegian Bokmål: 53%
- Polish: 88%
- Portuguese: 100%
- Spanish: 100%

### Misc

* [PR#556](https://codeberg.org/FitTrackee/FitTrackee/pulls/556) - API - minor refacto
* [PR#557](https://codeberg.org/FitTrackee/FitTrackee/pulls/557) - API - prepare SQLAlchemy migration

Thanks to the contributors:
- [@jmlich](https://github.com/jmlich)
- [@voodoopt](https://github.com/voodoopt)


## Version 0.8.3 (2024/05/09)

### Bugs Fixed

* [#546](https://codeberg.org/FitTrackee/FitTrackee/issues/546) - workout data are not refreshed after displaying segment

### Translations

* [PR#545](https://codeberg.org/FitTrackee/FitTrackee/pulls/545) - Translations update (Basque, Czech)

Translation status:
- Basque: 100%
- Czech: 25%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 74%
- Norwegian Bokmål: 53%
- Polish: 88%
- Spanish: 100%


Thanks to the contributors:
- [@jmlich](https://github.com/jmlich)
- [@urtzai](https://github.com/urtzai)


## Version 0.8.2 (2024/05/08)

### Translations

* [PR#540](https://codeberg.org/FitTrackee/FitTrackee/pulls/540) - Translations update (German)
* [PR#542](https://codeberg.org/FitTrackee/FitTrackee/pulls/542) - Translations update (Czech)
* [PR#544](https://codeberg.org/FitTrackee/FitTrackee/pulls/544) - Translations update (German, Czech)

Translation status:
- Basque: 88%
- Czech: 25%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 74%
- Norwegian Bokmål: 53%
- Polish: 88%
- Spanish: 100%

### Misc

* [PR#543](https://codeberg.org/FitTrackee/FitTrackee/pulls/543) - tools - replace black, flake8 and isort with ruff


Thanks to the contributors:
- [@jmlich](https://github.com/jmlich)
- [@OndrejZivny](https://github.com/OndrejZivny)
- [@qwerty287](https://github.com/qwerty287)


## Version 0.8.1 (2024/05/01)

### Features and enhancements

* [PR#527](https://codeberg.org/FitTrackee/FitTrackee/pulls/527) - improve Sports endpoints response time

### Bugs Fixed

* [PR#531](https://codeberg.org/FitTrackee/FitTrackee/pulls/531) - Minor navigation fixes on mobile
* [PR#532](https://codeberg.org/FitTrackee/FitTrackee/pulls/532) - Fix footer color on dark mode
* [PR#536](https://codeberg.org/FitTrackee/FitTrackee/pulls/536) - Accessibility fixes

### Translations

* [PR#526](https://codeberg.org/FitTrackee/FitTrackee/pulls/526) - Translations update (Dutch, Galician, Norwegian Bokmål)
* [PR#533](https://codeberg.org/FitTrackee/FitTrackee/pulls/533) - Translations update (Czech)
* [#534](https://codeberg.org/FitTrackee/FitTrackee/issues/534) - [translations request] Czech
* [PR#537](https://codeberg.org/FitTrackee/FitTrackee/pulls/537) - Translations update (Spanish)
* [PR#538](https://codeberg.org/FitTrackee/FitTrackee/pulls/538) - Translations update (Galician)

Translation status:
- Basque: 88%
- Czech: 15%
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 88%
- Italian: 74%
- Norwegian Bokmål: 53%
- Polish: 88%
- Spanish: 100%

### Misc

* [PR#528](https://codeberg.org/FitTrackee/FitTrackee/pulls/528) - README reworked
* [PR#530](https://codeberg.org/FitTrackee/FitTrackee/pulls/530) - specify AGPLv3 license


Thanks to the contributors:
- [@comradekingu](https://github.com/comradekingu)
- [@gallegonovato](https://github.com/gallegonovato)
- [@jderuiter](https://github.com/jderuiter)
- [@jmlich](https://github.com/jmlich)
- [@xmgz](https://github.com/xmgz)


## Version 0.8.0 (2024/04/21)

**FitTrackee** now lets you associate [equipment](https://docs.fittrackee.org/en/features/equipment.html) with workouts and filter workouts on notes.

### Features and enhancements

* [#259](https://codeberg.org/FitTrackee/FitTrackee/issues/259) - Feature request: "Equipment" that can be associated with workouts
* [#512](https://codeberg.org/FitTrackee/FitTrackee/issues/512) - Add ability to filter on notes in Workouts List

### Bugs Fixed

* [#508](https://codeberg.org/FitTrackee/FitTrackee/issues/508) - Stopped speed threshold unit is missing on sports list
* [3b6fa25](https://codeberg.org/FitTrackee/FitTrackee/commit/3b6fa25e72375b5790a10761cdf7772ebfc02fbb) - fix workouts table display on small resolutions
* [51758b4](https://codeberg.org/FitTrackee/FitTrackee/commit/51758b45cd9e343b07409a55618879e4a8c534eb) - fix on filters hiding on small resolutions

### Translations

* [PR#507](https://codeberg.org/FitTrackee/FitTrackee/pulls/507) Translations update (Galician)
* [PR#510](https://codeberg.org/FitTrackee/FitTrackee/pulls/510) Translations update (Spanish)
* [PR#511](https://codeberg.org/FitTrackee/FitTrackee/pulls/511) Translations update (Galician)
* [PR#521](https://codeberg.org/FitTrackee/FitTrackee/pulls/521) Translations update (Spanish)
* [PR#524](https://codeberg.org/FitTrackee/FitTrackee/pulls/524) Translations update (Spanish)

Translation status:
- Basque: 89%
- Dutch: 89%
- English: 100%
- French: 100%
- Galician: 99%
- German: 89%
- Italian: 75%
- Norwegian Bokmål: 53%
- Polish: 89%
- Spanish: 100%

### Misc

* [#502](https://codeberg.org/FitTrackee/FitTrackee/issues/502) - Remove deprecated commands
* [PR#506](https://codeberg.org/FitTrackee/FitTrackee/pulls/506) - CLI - update database commands


Thanks to the contributors:
- [@jat255](https://github.com/jat255)
- [@gallegonovato](https://github.com/gallegonovato)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.32 (2024/03/10)

### Bugs Fixed

* [#504](https://codeberg.org/FitTrackee/FitTrackee/issues/504) - Database migrations fail

### Translations

* [#496](https://codeberg.org/FitTrackee/FitTrackee/issues/496) Translations update (Dutch)
* [#499](https://codeberg.org/FitTrackee/FitTrackee/issues/499) Translations update (Polish)

Translation status:
- Basque: 100%
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 84%
- Norwegian Bokmål: 60%
- Polish: 100%
- Spanish: 100%


Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- Mariuz


## Version 0.7.31 (2024/02/10)

Basque is now available in FitTrackee interface.  

### Bugs Fixed

* [PR#495](https://codeberg.org/FitTrackee/FitTrackee/pulls/495) - fix menu display when clicking on application name

### Translations

* [#490](https://codeberg.org/FitTrackee/FitTrackee/issues/490) [Translation Request] EU - Basque 

Translation status:
- Basque: 100%
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 84%
- Norwegian Bokmål: 60%
- Polish: 99%
- Spanish: 100%

### Misc

* [PR#494](https://codeberg.org/FitTrackee/FitTrackee/pulls/494) - Update install-python command


Thanks to the contributors:
- [@erral](https://github.com/erral)


## Version 0.7.30 (2024/02/04)

### Features and enhancements

* [b748459](https://codeberg.org/FitTrackee/FitTrackee/commit/b7484598258b4891b5699e8e8512deee7977d517) - Update alert message colors on dark mode 

### Bugs Fixed

* [PR#481](https://codeberg.org/FitTrackee/FitTrackee/pulls/481) - Handle keyboard navigation on dropdowns
* [3821e37](https://codeberg.org/FitTrackee/FitTrackee/commit/3821e370228cf14cc73a9c3f17d47178e17e8842) - Make calendar arrows accessible to keyboard navigation 
* [PR#488](https://codeberg.org/FitTrackee/FitTrackee/pulls/488) - CLI - fix user creation when user already exists with same email
* [PR#489](https://codeberg.org/FitTrackee/FitTrackee/pulls/489) - Handle keyboard navigation on calendar

### Translations

* [PR#482](https://codeberg.org/FitTrackee/FitTrackee/pulls/482) - Translations update (Galician and Spanish)
* [PR#484](https://codeberg.org/FitTrackee/FitTrackee/pulls/484) - Translations update (German)

Translation status:
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 84%
- Norwegian Bokmål: 60%
- Polish: 99%
- Spanish: 100%

### Misc

* [aff4d68](https://codeberg.org/FitTrackee/FitTrackee/commit/aff4d68a913b9aee5a620c4fb7f6049410ad7724) - CI - update actions version 


Thanks to the contributors:
- [@gallegonovato](https://github.com/gallegonovato)
- [@qwerty287](https://github.com/qwerty287)
- [@xmgz](https://github.com/xmgz)


## Version 0.7.29 (2024/01/06)

### Features and enhancements

* [8aa4cff](https://codeberg.org/FitTrackee/FitTrackee/commit/8aa4cff2bb21c877e382c7498442ccef35935d5f) - Update loader color on dark theme 
* [#478](https://codeberg.org/FitTrackee/FitTrackee/issues/478) - Make application name clickable to access dashboard

### Bugs Fixed

* [PR#479](https://codeberg.org/FitTrackee/FitTrackee/pulls/479) - Minor fixes on UI

### Translations

* [PR#476](https://codeberg.org/FitTrackee/FitTrackee/pulls/476) - Translations update (Polish)
* [PR#477](https://codeberg.org/FitTrackee/FitTrackee/pulls/477) - Translations update (Dutch)

Translation status:
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 84%
- Norwegian Bokmål: 60%
- Polish: 100%
- Spanish: 100%

### Misc

* [PR#475](https://codeberg.org/FitTrackee/FitTrackee/pulls/475) - Build - use poetry-core instead of poetry


Thanks to the contributors:
- [@traxys](https://github.com/traxys)
- Mariuz
- Koen


## Version 0.7.28 (2023/12/23)

### Features and enhancements

* [PR#474](https://codeberg.org/FitTrackee/FitTrackee/pulls/474) - Improve links display

### Bugs Fixed

* [6e215aa](https://codeberg.org/FitTrackee/FitTrackee/commit/6e215aa52eba28b14f74f3484b23197f5f0ddd4d) - fix background color on dark theme when modal is displayed 

### Translations

* [PR#473](https://codeberg.org/FitTrackee/FitTrackee/pulls/473) - Translations update (Galician, Spanish and German)


Translation status:
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 84%
- Norwegian Bokmål: 60%
- Polish: 98%
- Spanish: 100%

Thanks to the contributors:
- [@gallegonovato](https://github.com/gallegonovato)
- [@qwerty287](https://github.com/qwerty287)
- [@xmgz](https://github.com/xmgz)


## Version 0.7.27 (2023/12/20)

### Features and enhancements

* [#113](https://codeberg.org/FitTrackee/FitTrackee/issues/113) - add a dark mode
* [PR#464](https://codeberg.org/FitTrackee/FitTrackee/pulls/464) - Update user preferences display 
* [PR#471](https://codeberg.org/FitTrackee/FitTrackee/pulls/471) - add new sport: "Cycling (Trekking)"

### Bugs Fixed

* [PR#469](https://codeberg.org/FitTrackee/FitTrackee/pulls/469) - change UI display only on login ou user preferences update 
* [PR#472](https://codeberg.org/FitTrackee/FitTrackee/pulls/472) - fix redirection when resetting password

### Translations

* [PR#468](https://codeberg.org/FitTrackee/FitTrackee/pulls/468) - Translations update (Galician & Spanish)

### Misc

* [#456](https://codeberg.org/FitTrackee/FitTrackee/issues/456) - Drop PostgreSQL 11 support


Translation status:
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 99%
- Italian: 85%
- Norwegian Bokmål: 61%
- Polish: 99%
- Spanish: 99%

Thanks to the contributors:
- [@DavidHenryThoreau](https://github.com/DavidHenryThoreau)
- [@gallegonovato](https://github.com/gallegonovato)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.26 (2023/11/19)

### Bugs Fixed

* [#224](https://codeberg.org/FitTrackee/FitTrackee/issues/224) - Missing elevation results in incorrect ascent/descent total


### Translations

* [PR#444](https://codeberg.org/FitTrackee/FitTrackee/pulls/444) - Translations update (Norwegian Bokmål)


### Misc

In addition to dependencies update:

* [PR#449](https://codeberg.org/FitTrackee/FitTrackee/pulls/449) - Update vue, tooling and chart library
* [PR#450](https://codeberg.org/FitTrackee/FitTrackee/pulls/450) - Update gpxpy to 1.6.1


Translation status:
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 85%
- Norwegian Bokmål: 61%
- Polish: 100%
- Spanish: 100%

Thanks to the contributors:
- [@comradekingu](https://github.com/comradekingu)


## Version 0.7.25 (2023/10/08)

### Bugs Fixed

* [#441](https://codeberg.org/FitTrackee/FitTrackee/issues/441) - Errors after upgrade to 0.7.24


## Version 0.7.24 (2023/10/04)

### Bugs Fixed

* [PR#433](https://codeberg.org/FitTrackee/FitTrackee/pulls/433) - Handle encoded password in EMAIL_URL

### Translations

* [PR#427](https://codeberg.org/FitTrackee/FitTrackee/pulls/427) - fix typos and translations + refacto
* [PR#431](https://codeberg.org/FitTrackee/FitTrackee/pulls/431) - Translations update (Galician)

### Misc

* [PR#428](https://codeberg.org/FitTrackee/FitTrackee/pulls/428) - CI - Add PostgreSQL 16
* [2bcff2e](https://codeberg.org/FitTrackee/FitTrackee/commit/2bcff2edc7308f8ec4a59b30dd482025bf7396e7) - API - update Flask to 3.0+ 
* [PR#436](https://codeberg.org/FitTrackee/FitTrackee/pulls/436) - CI - Add Python 3.12
* [PR#438](https://codeberg.org/FitTrackee/FitTrackee/pulls/438) - CI - update workflows


Translation status:
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 85%
- Norwegian Bokmål: 35%
- Polish: 100%
- Spanish: 100%

Thanks to the contributors:
- [@xmgz](https://github.com/xmgz)


## Version 0.7.23 (2023/09/14)

### Bugs Fixed

* [PR#421](https://codeberg.org/FitTrackee/FitTrackee/pulls/421) - remove darksky from available weather providers in .env
* [PR#426](https://codeberg.org/FitTrackee/FitTrackee/pulls/426) - Update default tile server (thanks to [@astridx](https://github.com/astridx))

### Misc

* [PR#422](https://codeberg.org/FitTrackee/FitTrackee/pulls/422) - CI - fix e2e tests with packaged version


## Version 0.7.22 (2023/08/23)

### Bugs Fixed

* [PR#411](https://codeberg.org/FitTrackee/FitTrackee/pulls/411) - Fix various typos
* [PR#416](https://codeberg.org/FitTrackee/FitTrackee/pulls/416) - fix modal navigation and closing


### Translations

* [PR#410](https://codeberg.org/FitTrackee/FitTrackee/pulls/410) - Translations update (German)
* [PR#415](https://codeberg.org/FitTrackee/FitTrackee/pulls/415) - Translations update (Polish)
* [PR#417](https://codeberg.org/FitTrackee/FitTrackee/pulls/417) - Translations update (Polish)
* [PR#418](https://codeberg.org/FitTrackee/FitTrackee/pulls/418) - Translations update (Dutch)

Translation status:
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 85%
- Norwegian Bokmål: 35%
- Polish: 100%
- Spanish: 100%

Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- [@qwerty287](https://github.com/qwerty287)
- Mariusz


## Version 0.7.21 (2023/07/30)

### Bugs Fixed

* [#407](https://codeberg.org/FitTrackee/FitTrackee/issues/407) - Workout display error when speeds are zero


### Misc

* [PR#409](https://codeberg.org/FitTrackee/FitTrackee/pulls/409) - CI - update actions version


## Version 0.7.20 (2023/07/22)

### Features and enhancements

* [#400](https://codeberg.org/FitTrackee/FitTrackee/issues/400) - Add new sport: open water swimming


### Bugs Fixed

* [PR#398](https://codeberg.org/FitTrackee/FitTrackee/pulls/398) - Fix language dropdown label
* [#402](https://codeberg.org/FitTrackee/FitTrackee/issues/402) - handle gpx file without elevation


### Translations

* [PR#399](https://codeberg.org/FitTrackee/FitTrackee/pulls/399) - Translations update (Galician)
* [PR#401](https://codeberg.org/FitTrackee/FitTrackee/pulls/401) - Translations update (Galician and Polish)
* [PR#406](https://codeberg.org/FitTrackee/FitTrackee/pulls/406) - Translations update (Galician and Spanish)


Translation status:
- Dutch: 97%
- English: 100%
- French: 100%
- Galician: 100%
- German: 97%
- Italian: 85%
- Norwegian Bokmål: 35%
- Polish: 56%
- Spanish: 100%

Thanks to the contributors:
- [@gallegonovato](https://github.com/gallegonovato)
- [@xmgz](https://github.com/xmgz)
- Mariusz

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.19 (2023/07/15)

### Features and enhancements

* [PR#380](https://codeberg.org/FitTrackee/FitTrackee/pulls/380) - Update documentation link
* [#390](https://codeberg.org/FitTrackee/FitTrackee/issues/390) - Improve UI
* [#391](https://codeberg.org/FitTrackee/FitTrackee/issues/391) - Add new sport: paragliding


### Bugs Fixed

* [#384](https://codeberg.org/FitTrackee/FitTrackee/issues/384) - Inconsistent page with between workout with and without GPS data
* [#393](https://codeberg.org/FitTrackee/FitTrackee/issues/393) - PIL.Image module has no attribute ANTIALIAS


### Translations

* [PR#394](https://codeberg.org/FitTrackee/FitTrackee/pulls/394) - Translations update (Galician)
* [PR#397](https://codeberg.org/FitTrackee/FitTrackee/pulls/397) - Translations update (Spanish)


### Documentation

* [PR#386](https://codeberg.org/FitTrackee/FitTrackee/pulls/386) - Minor fix in CONTRIBUTING.md
* [PR#388](https://codeberg.org/FitTrackee/FitTrackee/pulls/388) - Minor typo in CONTRIBUTING.md


### Misc

* [#395](https://codeberg.org/FitTrackee/FitTrackee/issues/395) - CI - test a packaged version of FitTrackee
* [cc3fe1c](https://codeberg.org/FitTrackee/FitTrackee/commit/cc3fe1c82e6fb9f4d5ba94f0b8a9763540bbcab4) CI - update python and postgresql default versions


Translation status:
- Dutch: 97%
- English: 100%
- French: 100%
- Galician: 98%
- German: 97%
- Italian: 85%
- Norwegian Bokmål: 35%
- Polish: 42%
- Spanish: 100%

Thanks to the contributors:
- [@dkm](https://github.com/dkm)
- [@gallegonovato](https://github.com/gallegonovato)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.18 (2023/06/25)

Polish is available in FitTrackee interface ([partially translated](https://hosted.weblate.org/languages/pl/fittrackee/)).  
Documentation is now translated in French (**note**: documentation translations are not yet available on Weblate).

**Important**: Python 3.7 is no longer supported, the minimum version is now Python 3.8.1.

### Translations

* [#351](https://codeberg.org/FitTrackee/FitTrackee/issues/351) - [Translation Request] Polish
* [PR#370](https://codeberg.org/FitTrackee/FitTrackee/pulls/370) - Translations update (Dutch, thanks to [@bjornclauw](https://github.com/bjornclauw))
* [PR#371](https://codeberg.org/FitTrackee/FitTrackee/pulls/371) - Translations update (Polish, thanks to Mariusz on Weblate)
* [PR#375](https://codeberg.org/FitTrackee/FitTrackee/pulls/375) - Translations update (French, thanks to [@Thovi98](Https://Github.Com/Thovi98))
* [PR#376](https://codeberg.org/FitTrackee/FitTrackee/pulls/376) - Translations update (German, thanks to [@qwerty287](https://github.com/qwerty287))


### Documentation

* [1375986](https://codeberg.org/FitTrackee/FitTrackee/commit/1375986837321fa356decadcff89bfc2144c345e) - Change documentation theme for Furo
* [#377](https://codeberg.org/FitTrackee/FitTrackee/issues/377) - Init documentation translation


### Misc

* [#354](https://codeberg.org/FitTrackee/FitTrackee/issues/354) - Drop support for Python 3.7
* [PR#374](https://codeberg.org/FitTrackee/FitTrackee/pulls/374) - Docker - install fittrackee in a virtualenv 


Translation status:
- Dutch: 100%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 87%
- Norwegian Bokmål: 36%
- Polish: 43%
- Spanish: 100%

Thanks to all contributors.


## Version 0.7.17 (2023/06/03)

### Translations

* [PR#366](https://codeberg.org/FitTrackee/FitTrackee/pulls/366), [PR#369](https://codeberg.org/FitTrackee/FitTrackee/pulls/369) - Translations update from Hosted Weblate (Galician, thanks to [@xmgz](https://github.com/xmgz))
* [PR#367](https://codeberg.org/FitTrackee/FitTrackee/pulls/367) - Translations update (Spanish, French)

Translation status:
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 100%
- German: 99%
- Italian: 87%
- Norwegian Bokmål: 36%
- Polish: 3%
- Spanish: 100%


## Version 0.7.16 (2023/05/29)

### Features and enhancements

* [PR#358](https://codeberg.org/FitTrackee/FitTrackee/pulls/358) - Add user preference for filtering of GPX speed data


### Bugs Fixed

* [#359](https://codeberg.org/FitTrackee/FitTrackee/issues/359) - Footer overlaps content on user preferences page


### Translations

* [PR#350](https://codeberg.org/FitTrackee/FitTrackee/pulls/350) - Translations update from Hosted Weblate (Galician)
* [PR#352](https://codeberg.org/FitTrackee/FitTrackee/pulls/352) - Translations update from Hosted Weblate (Dutch)
* [PR#356](https://codeberg.org/FitTrackee/FitTrackee/pulls/356) - Init Polish translation files
* [PR#357](https://codeberg.org/FitTrackee/FitTrackee/pulls/357) - Translations update from Hosted Weblate (Polish)
* [PR#365](https://codeberg.org/FitTrackee/FitTrackee/pulls/365) - Translations update from Hosted Weblate (Spanish)

Translation status:
- Dutch: 99%
- English: 100%
- French: 100%
- Galician: 99%
- German: 99%
- Italian: 87%
- Norwegian Bokmål: 36%
- Polish: 3%
- Spanish: 100%

**Note:** Polish is not yet available in FitTrackee interface.

Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- [@gallegonovato](https://github.com/gallegonovato)
- [@gnu-ewm](https://github.com/gnu-ewm)
- [@jat255](https://github.com/jat255)
- [@xmgz](https://github.com/xmgz)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.15 (2023/04/12)

Among enhancements and fixes, **FitTrackee** is now available in Galician, Spanish and partially in Norwegian Bokmål (see translation status below).

**Note**: **DarkSky** API support is removed, since the service shut down on March 31, 2023.


### Features and enhancements

* [#319](https://codeberg.org/FitTrackee/FitTrackee/issues/319) - Add cli to create users
* [#329](https://codeberg.org/FitTrackee/FitTrackee/issues/329) - Make "start elevation axis at zero" sticky
* [#333](https://codeberg.org/FitTrackee/FitTrackee/issues/333) - Feature request: filter workouts by title
* [#338](https://codeberg.org/FitTrackee/FitTrackee/issues/338) - Display relevant error message when <time> is missing in GPX file

### Bugs Fixed

* [#328](https://codeberg.org/FitTrackee/FitTrackee/issues/328) - GPX speed and altitude track has incorrect units on x-axis when imperial
* [b29ed7a](https://codeberg.org/FitTrackee/FitTrackee/commit/b29ed7a31daaf40b149ed33cdb1ddc0144f56161) - fix privacy policy message display on dashboard

### Translations

* [#250](https://codeberg.org/FitTrackee/FitTrackee/issues/250) - [Translation Request] Norwegian Bokmål
* [#320](https://codeberg.org/FitTrackee/FitTrackee/issues/320) - [Translation Request] Spanish
* [#323](https://codeberg.org/FitTrackee/FitTrackee/issues/323) - [Translation Request] Galician
* [06ba975](https://codeberg.org/FitTrackee/FitTrackee/commit/06ba975302af222089392c424edf95e91d645437), [bcc568e](https://codeberg.org/FitTrackee/FitTrackee/commit/bcc568ef59ab99f3c164c6231ab3759fc8a30038), [ea0ac99](https://codeberg.org/FitTrackee/FitTrackee/commit/ea0ac99bdf1dbe645ada7ddd35b4b94815eca775) - Translations update (German)
* [a458f5f](https://codeberg.org/FitTrackee/FitTrackee/commit/a458f5f275f51b2f9311de0ed51b0a9b537db94e) - Translations update (Dutch)
* [075aeb9](https://codeberg.org/FitTrackee/FitTrackee/commit/075aeb95e620c06f3ac324d2534d9c9f6660b596) - Translations update (French)
* [60e164d](https://codeberg.org/FitTrackee/FitTrackee/commit/60e164d7201fc520cd051f2858860a83783443a7) - Translations update (Italian)

Translation status:
- Dutch: 98%
- English: 100%
- French: 100%
- Galician: 100%
- German: 100%
- Italian: 87%
- Norwegian Bokmål: 35%
- Spanish: 100%

### Misc

* [#318](https://codeberg.org/FitTrackee/FitTrackee/issues/318) - Remove DarkSky Weather provider


Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- [@comradekingu](https://github.com/comradekingu)
- [@jat255](https://github.com/jat255)
- [@gallegonovato ](https://github.com/gallegonovato )
- [@qwerty287](https://github.com/qwerty287)
- [@xmgz](https://github.com/xmgz)
- J. Lavoie from Weblate
- mondstern from Weblate


**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.14 (2023/03/08)

### Bugs Fixed

* [#314](https://codeberg.org/FitTrackee/FitTrackee/issues/314) - GPX file is not deleted when the process fails

### Translations

* [PR#315](https://codeberg.org/FitTrackee/FitTrackee/pulls/315) - Translations update from Hosted Weblate (Dutch, thanks to [@bjornclauw](https://github.com/bjornclauw))


## Version 0.7.13 (2023/03/05)

This version allows to display the instance privacy policy. A user must agree to the privacy policy to register.  
A default policy is available and a custom policy can be defined in the administration.  
**Note:** After **FitTrackee** upgrade, a message will be displayed to all users in order to review the policy.  

A user can now request a data export (containing user info, workout data and uploaded gpx files).

Lastly, additional information that may be useful to users can be displayed in **About** page.


### Features and enhancements

* [#301](https://codeberg.org/FitTrackee/FitTrackee/issues/301) - add privacy policy
* [#304](https://codeberg.org/FitTrackee/FitTrackee/issues/304) - add user data export
* [#305](https://codeberg.org/FitTrackee/FitTrackee/issues/305) - add additional information in About page

### Bugs Fixed

* [PR#307](https://codeberg.org/FitTrackee/FitTrackee/pulls/307) - Minor fixes
  * update workout and map files name
  * fix error message when api is not running
  * fix modal position

### Translations

* [PR#297](https://codeberg.org/FitTrackee/FitTrackee/pulls/297) - Translations update from Hosted Weblate (Dutch)
* [PR#308](https://codeberg.org/FitTrackee/FitTrackee/pulls/308) - Translations update from Hosted Weblate (Dutch)
* [PR#310](https://codeberg.org/FitTrackee/FitTrackee/pulls/310) - Translations update from Hosted Weblate (Dutch and German)

Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- [@qwerty287](https://github.com/qwerty287)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.12 (2023/02/16)

### Translations

* [PR#290](https://codeberg.org/FitTrackee/FitTrackee/pulls/290) - Translations update from Hosted Weblate (German, thanks to [@qwerty287](https://github.com/qwerty287))

### Misc

* [#294](https://codeberg.org/FitTrackee/FitTrackee/issues/294) - drop PostgreSQL10 support
* dependencies update


## Version 0.7.11 (2022/12/31)

### Features and enhancements

* [PR#265](https://codeberg.org/FitTrackee/FitTrackee/pulls/265) - Implementing alternative weather API (VisualCrossing.com)  
  **Note**: A new environment variable must be to set to configure the weather data provider: `WEATHER_API_PROVIDER` (see [documentation](https://docs.fittrackee.org/en/installation/index.html#weather-data))

### Translations

* [PR#287](https://codeberg.org/FitTrackee/FitTrackee/pulls/287) - Translations update from Hosted Weblate (Dutch)
* [PR#289](https://codeberg.org/FitTrackee/FitTrackee/pulls/289) - Translations update from Hosted Weblate (German)


Thanks to the contributors:
- [@bjornclauw](https://github.com/bjornclauw)
- [@jat255 ](https://github.com/jat255 )
- [@qwerty287](https://github.com/qwerty287)


## Version 0.7.10 (2022/12/21)

FitTrackee is now available in Italian (thanks to [@dperruso](https://github.com/dperruso)).

### Features and enhancements

* [#92](https://codeberg.org/FitTrackee/FitTrackee/issues/92) - Add ascent and descent parameters in workout import without GPX file

### Translations

* [#279](https://codeberg.org/FitTrackee/FitTrackee/issues/279) - [Translation Request] - Italian (thanks to [@dperruso](https://github.com/dperruso))
* [c88a515](https://codeberg.org/FitTrackee/FitTrackee/commit/c88a5158fea5f9e2fa8c41ecc2c100f6d9319371) - Translations update from Hosted Weblate (Dutch, thanks to [@bjornclauw](https://github.com/bjornclauw))
* [f96dcef](https://codeberg.org/FitTrackee/FitTrackee/commit/f96dcef0dc69d00f65a036fa2e33c22612004cb1) - Translations update (German)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.9 (2022/12/11)

### Features and enhancements

* [#280](https://codeberg.org/FitTrackee/FitTrackee/issues/280) - New sport: Mountaineering

### Translations

* [PR#278](https://codeberg.org/FitTrackee/FitTrackee/pulls/278) - Translations update from Hosted Weblate (German, thanks to [@qwerty287](https://github.com/qwerty287))
* [PR#282](https://codeberg.org/FitTrackee/FitTrackee/pulls/282) - Init italian translation files

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.8 (2022/11/30)

FitTrackee is now available in Dutch (thanks to [@bjornclauw](https://github.com/bjornclauw)).


### Translations

* [#270](https://codeberg.org/FitTrackee/FitTrackee/issues/270) - [translations request] Dutch (Nederlands)


## Version 0.7.7 (2022/11/27)

### Features and enhancements

* [#258](https://codeberg.org/FitTrackee/FitTrackee/issues/258) - Request: parse links in notes area (thanks to [@jat255](https://github.com/jat255))

### Bugs Fixed

* [PR#271](https://codeberg.org/FitTrackee/FitTrackee/pulls/271) - Fix workouts creation

### Translations

* [PR#273](https://codeberg.org/FitTrackee/FitTrackee/pulls/273) - Init Dutch translations files

### Misc

* [PR#274](https://codeberg.org/FitTrackee/FitTrackee/pulls/274) - Tests parallelization
* [PR#275](https://codeberg.org/FitTrackee/FitTrackee/pulls/275) - Disable worker entry point

**Note:** `fittrackee_worker` command is disabled, please use existing flask-dramatiq CLI (see [documentation](https://docs.fittrackee.org/en/installation/index.html#from-pypi))

## Version 0.7.6 (2022/11/09)

### Translations

* [3c8d9c2](https://codeberg.org/FitTrackee/FitTrackee/commit/3c8d9c262358958346125dd286f09ed9881fda4b) - fix api locale file (remove trailing comma) 

### Misc

* dev dependencies update


## Version 0.7.5 (2022/11/09)

### Bugs Fixed

* [#264](https://codeberg.org/FitTrackee/FitTrackee/issues/264) - UI has white and gray background

### Translations

* [#266](https://codeberg.org/FitTrackee/FitTrackee/issues/266) - Translations update from Hosted Weblate (German, thanks to [@qwerty287](https://github.com/qwerty287))


## Version 0.7.4 (2022/11/05)

### Bugs Fixed

* [#260](https://codeberg.org/FitTrackee/FitTrackee/issues/260) - Files size is not checked in zip archive
* [#261](https://codeberg.org/FitTrackee/FitTrackee/issues/261) - The API should return an error when the number of files in an archive exceeds the limit

Note: archive import still needs some improvements (see [#89](https://codeberg.org/FitTrackee/FitTrackee/issues/89))

### Translations

* [b1536fc](https://codeberg.org/FitTrackee/FitTrackee/pulls/262/commits/b1536fc637649c4c32a88af6d96c131f05bc1742) - fix french translations in administration 

### Documentation

* [#257](https://codeberg.org/FitTrackee/FitTrackee/issues/257) - Add client_max_body_size note to example nginx config 

Thanks to [@jat255](https://github.com/jat255) 


## Version 0.7.3 (2022/11/01)

### Features and enhancements

* [#112](https://codeberg.org/FitTrackee/FitTrackee/issues/112) - allow user to change date format
* [#244](https://codeberg.org/FitTrackee/FitTrackee/issues/244) - New sport type: "Virtual Ride"

Thanks to [@jat255](https://github.com/jat255) 

### Bugs Fixed

* [#246](https://codeberg.org/FitTrackee/FitTrackee/issues/246) - Add support to PostgreSQL 15
* [#247](https://codeberg.org/FitTrackee/FitTrackee/issues/247) - Segments duration is displayed with microseconds

### Translations

* [PR#252](https://codeberg.org/FitTrackee/FitTrackee/issues/252) - init Norwegian Bokmål translations files

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.7.2 (2022/09/21)

### Translations

* [PR#242](https://codeberg.org/FitTrackee/FitTrackee/issues/242) - Translations update from Weblate (German, thanks to [@qwerty287](https://github.com/qwerty287))


## Version 0.7.1 (2022/09/21)

### Bugs Fixed

* [PR#241](https://codeberg.org/FitTrackee/FitTrackee/issues/241) - Add missing password strength estimation package (german)

### Translations

* [PR#239](https://codeberg.org/FitTrackee/FitTrackee/issues/239) - Translations update from Weblate (German, thanks to [@qwerty287](https://github.com/qwerty287))
* [cb9d02f](https://codeberg.org/FitTrackee/FitTrackee/commit/cb9d02ff1d047e9abd80a87121796f94376b54d3) - Update OAuth 2.0 translations (English & French)


## Version 0.7.0 (2022/09/19)

### Features and enhancements

* [#88](https://codeberg.org/FitTrackee/FitTrackee/issues/88) - OAuth 2.0 access token for api access
* [#231](https://codeberg.org/FitTrackee/FitTrackee/issues/231) - Invalidate token on logout
* [PR#236](https://codeberg.org/FitTrackee/FitTrackee/issues/236) - Add API rate limits

### Bugs Fixed

* [#232](https://codeberg.org/FitTrackee/FitTrackee/issues/232) - Speed chart can not be hidden
* [#237](https://codeberg.org/FitTrackee/FitTrackee/issues/237) - Can not edit a workout when notes value is null

### Translations

* [PR#212](https://codeberg.org/FitTrackee/FitTrackee/issues/212) - Translations update from Hosted Weblate (thanks to J. Lavoie)

**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.6.12 (2022/09/14)

### Issues Closed

#### Bugs Fixed

* [#230](https://codeberg.org/FitTrackee/FitTrackee/issues/230) - Database problem after upgrade to 0.6.11

### Pull Requests

#### Misc

* [#225](https://codeberg.org/FitTrackee/FitTrackee/pulls/225) - Fix grammar issue

Thanks to [@Skylan0916](Https://Github.Com/Skylan0916)

In this release 1 issue was closed.  
**Note:** This release contains a fix on the last database migration that will be executed only on versions lower than v0.6.11 (no data differences with v0.6.11, the fix allows to execute the migration on Postgres<12)  
(see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html)).


## Version 0.6.11 (2022/07/27)

### Issues Closed

#### Bugs Fixed

* [#213](https://codeberg.org/FitTrackee/FitTrackee/issues/213) - Statistics - When using imperial measurements, ascent/descent should be in ft not mi

### Pull Requests

#### Features

* [#223](https://codeberg.org/FitTrackee/FitTrackee/pulls/223) - Display ascent record icon
* [#167](https://codeberg.org/FitTrackee/FitTrackee/pulls/167) - Added ascent record to Dashboard 
* [#162](https://codeberg.org/FitTrackee/FitTrackee/pulls/162) - Added total elevation to dashboard 

Thanks to [@Fmstrat](https://github.com/Fmstrat)

In this release 1 issue was closed.  
**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


### Version 0.6.10 (2022/07/13)

### Issues Closed

#### Bugs Fixed

* [#210](https://codeberg.org/FitTrackee/FitTrackee/issues/210) - ERROR - could not download 6 tiles  
  **Note**: for tile server requiring subdomains, see the new environment variable [`STATICMAP_SUBDOMAINS`](https://docs.fittrackee.org/en/installation/environments_variables.html#envvar-STATICMAP_SUBDOMAINS)

### Pull Requests

#### Bugs Fixed

* [#209](https://codeberg.org/FitTrackee/FitTrackee/pulls/209) - Incorrect duration with track containing multiple segments

Thanks to [@gorgobacka](https://github.com/gorgobacka)

In this release 1 issue was closed.  


## Version 0.6.9 (2022/07/03)

FitTrackee is now available in German (thanks to [@gorgobacka](https://github.com/gorgobacka)).  
And translations can be updated on Weblate.

### Issues Closed

#### Features

* [#200](https://codeberg.org/FitTrackee/FitTrackee/issues/200) - Detect browser language to use matching translation if available

#### Bugs Fixed

* [PR#208](https://codeberg.org/FitTrackee/FitTrackee/pulls/208) - fix order on records cards
* [#201](https://codeberg.org/FitTrackee/FitTrackee/issues/201) - html lang attribute is not updated when changing language

#### Translations

* [PR#197](https://codeberg.org/FitTrackee/FitTrackee/pulls/197) - Translations update from Weblate (French)
* [#196](https://codeberg.org/FitTrackee/FitTrackee/issues/196) - Use translation management tool
* [#190](https://codeberg.org/FitTrackee/FitTrackee/issues/190) - Add German translation

In this release 4 issues were closed.  

Thanks to the contributors:
- [@gorgobacka](https://github.com/gorgobacka)
- J. Lavoie (from Weblate)


## Version 0.6.8 (2022/06/22)

### Issues Closed

#### Bugs Fixed

* [#193](https://codeberg.org/FitTrackee/FitTrackee/issues/193) - Allow deleting a workout when files are missing
* [#192](https://codeberg.org/FitTrackee/FitTrackee/issues/192) - Returns 404 instead of 500 when map file not found
* [#191](https://codeberg.org/FitTrackee/FitTrackee/issues/191) - Layout issue on Workouts page

### Misc

* change gpx and map file naming (included in [PR#195](https://codeberg.org/FitTrackee/FitTrackee/pulls/195))  
  Note: it does not affect previously imported files
* [cc4287e](https://codeberg.org/FitTrackee/FitTrackee/commit/cc4287ed327faaba268a0c689841d16a7aecc3fb) - Fix docker env file

In this release 3 issues were closed.  

## Version 0.6.7 (2022/06/11)

### Issues Closed

#### Bugs Fixed

* [#156](https://codeberg.org/FitTrackee/FitTrackee/issues/156) - Process gpx file with offset

In this release 1 issue was closed.  


## Version 0.6.6 (2022/05/29)

### Misc

No new features in this release, only dependencies update and code refacto before introducing new features.


## Version 0.6.5 (2022/04/24)

It is now possible to start FitTrackee without a configured SMTP provider (see [documentation](https://docs.fittrackee.org/en/installation/emails.html)).
It reduces pre-requisites for single-user instances.

To manage users, a new [CLI](https://docs.fittrackee.org/en/cli.html) is available.


### Issues Closed

#### Features

* [#180](https://codeberg.org/FitTrackee/FitTrackee/issues/180) - allow using FitTrackee without SMTP server

In this release 1 issue was closed.  


## Version 0.6.4 (2022/04/23)

### Issues Closed

#### Bugs Fixed

* [#178](https://codeberg.org/FitTrackee/FitTrackee/issues/178) - cannot send email with TLS

In this release 1 issue was closed.  


## Version 0.6.3 (2022/04/09)

### Pull Requests

#### Bugs Fixed

* [#177](https://codeberg.org/FitTrackee/FitTrackee/pulls/177) - Minor fixes 
  * add missing translation 
  * fix 'Add Workout' card position on small screens


## Version 0.6.2 (2022/04/03)

### Issues Closed

#### Bugs Fixed

* [#175](https://codeberg.org/FitTrackee/FitTrackee/issues/175) - Distance card on dashboard is not refreshed
* [#173](https://codeberg.org/FitTrackee/FitTrackee/issues/173) - link to user profile in workout card is incorrect

In this release 2 issues were closed.  


## Version 0.6.1 (2022/03/27)

### Issues Closed

#### Bugs Fixed

* [#171](https://codeberg.org/FitTrackee/FitTrackee/issues/171) - Stats chart is not updated correctly 

In this release 1 issue was closed.  


## Version 0.6.0 (2022/03/27)

This version introduces some changes on [user registration](https://docs.fittrackee.org/en/features/account_and_preferences.html).  
From now on, a user needs to confirm his account after registration (an email with confirmation instructions is sent after registration).


### Issues Closed

#### Features

* [#155](https://codeberg.org/FitTrackee/FitTrackee/issues/155) -  Improve user registration
* [#106](https://codeberg.org/FitTrackee/FitTrackee/issues/106) -  Allow user to update email

#### Bugs Fixed

* [#169](https://codeberg.org/FitTrackee/FitTrackee/issues/169) -  user picture is not refreshed after update

### Pull Requests

#### Bugs Fixed

* [#161](https://codeberg.org/FitTrackee/FitTrackee/pulls/161) - Minor translation issue on 'Farthest'
* [#160](https://codeberg.org/FitTrackee/FitTrackee/pulls/160) - Minor translation issue on APP_ERROR

Thanks to [@Fmstrat](https://github.com/Fmstrat)

In this release 3 issues were closed.  
**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.5.7 (2022/02/13)

This release contains several fixes including security fixes.  
Thanks to [@DanielSiersleben](https://github.com/DanielSiersleben) for the report.

And from now on, admin account is not created on application initialization.  
A new command is added to set administration rights on the account created after registration 
(see [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))

### Issues Closed

#### Misc

* [#149](https://codeberg.org/FitTrackee/FitTrackee/issues/149) - improve database initialisation

### Pull Requests

#### Security

* [#152](https://codeberg.org/FitTrackee/FitTrackee/pulls/152) - Fixes and improvements:
  - set autoescape on jinja templates

* [#151](https://codeberg.org/FitTrackee/FitTrackee/pulls/151) - fix security issues:
  - sanitize input when serving images
  - sanitize inputs when serving map tiles
  - allow only alphanumeric characters and '_' in username

#### Misc

* [#152](https://codeberg.org/FitTrackee/FitTrackee/pulls/152) - Fixes and improvements:
  - fix dramatiq warning when launching workers w/ script entrypoint
  - check app config before dropping database, to avoid deleting data on production
  - remove dotenv warning

In this release 1 issue was closed.


## Version 0.5.6 (2022/02/05)

### Issues Closed

#### Bugs Fixed

* [#146](https://codeberg.org/FitTrackee/FitTrackee/issues/146) - incorrect label on workouts filters

### Pull Requests

* [#145](https://codeberg.org/FitTrackee/FitTrackee/pulls/145) - fix on database models 


In this release 1 issue was closed.  
**Note:** This release contains database migration (see upgrade instructions in [documentation](https://docs.fittrackee.org/en/installation/upgrade.html))


## Version 0.5.5 (2022/01/19)

### Issues Closed

#### New Features

* [#140](https://codeberg.org/FitTrackee/FitTrackee/issues/140) - Add a fullscreen control to workout map
* [#138](https://codeberg.org/FitTrackee/FitTrackee/issues/138) - Add control to reset map to initial position
* [#135](https://codeberg.org/FitTrackee/FitTrackee/issues/135) - Start and finish markers
* [#134](https://codeberg.org/FitTrackee/FitTrackee/issues/134) - Wind direction

#### Bugs Fixed

* [877fa0f](https://codeberg.org/FitTrackee/FitTrackee/commit/877fa0faaabc0130402638905fe04f84563eb278) - fix sport icon color (when changed) on calendar on small resolutions

In this release 4 issues were closed.


## Version 0.5.4 (2022/01/01)

### Issues Closed

#### Bugs Fixed

* [#131](https://codeberg.org/FitTrackee/FitTrackee/issues/131) - No workouts displayed on calendar

In this release 1 issue was closed.


## Version 0.5.3 (2022/01/01)

### Issues Closed

#### Bugs Fixed

* [#129](https://codeberg.org/FitTrackee/FitTrackee/issues/129) - Display only active sports when editing a workout
* [#127](https://codeberg.org/FitTrackee/FitTrackee/issues/127) - parse_email_url() can't validate a legitimate EMAIL_URI such as "smtp://localhost:25"

In this release 2 issues were closed.


## Version 0.5.2 (2021/12/19)

### Issues Closed

#### New Features

* [#123](https://codeberg.org/FitTrackee/FitTrackee/issues/123) - Allow user to reset preferences for a sport
* [#121](https://codeberg.org/FitTrackee/FitTrackee/issues/121) - Add activity : snowshoes

In this release 2 issues were closed.  
**Note:** This release contains database migration.


## Version 0.5.1 (2021/11/30)

### Issues Closed

#### New Features

* [#116](https://codeberg.org/FitTrackee/FitTrackee/issues/116) - Better UI for Speed and Elevation buttons in the graph of the Workout screen
* [#115](https://codeberg.org/FitTrackee/FitTrackee/issues/115) - Add option to download the GPX file of a Workout
* [#5](https://codeberg.org/FitTrackee/FitTrackee/issues/5) - Display a chart with average speed

In this release 3 issues were closed.  


## Version 0.5.0 (2021/11/14)

### Issues Closed

#### New Features

* [#99](https://codeberg.org/FitTrackee/FitTrackee/issues/99) - Display workout with imperial units 
* [#91](https://codeberg.org/FitTrackee/FitTrackee/issues/91) - Display elevation chart with min and max altitude of workout
* [#90](https://codeberg.org/FitTrackee/FitTrackee/issues/90) - Add user sports preferences
* [#18](https://codeberg.org/FitTrackee/FitTrackee/issues/18) - Better UI

#### Bugs Fixed

* [#95](https://codeberg.org/FitTrackee/FitTrackee/issues/95) - Some workouts seem to be missing on statistics chart

#### Misc

* [#104](https://codeberg.org/FitTrackee/FitTrackee/issues/104) - Switch to AGPLv3 license

### Pull Requests

* [#101](https://codeberg.org/FitTrackee/FitTrackee/pulls/101) - Docker updates for full files 
* [#100](https://codeberg.org/FitTrackee/FitTrackee/pulls/100) - Add client application in docker for development
* [#98/#109](https://codeberg.org/FitTrackee/FitTrackee/pulls/109) - Added stopped_speed_threshold to support slow movement
* [#84/#93](https://codeberg.org/FitTrackee/FitTrackee/pulls/93) - Add elevation data and new sports

In this release 6 issues were closed.  
**Note:** This release contains database migrations.

Thanks to the contributors:
- [@Fmstrat](https://github.com/Fmstrat)
- [@paf38](https://github.com/paf38)


## Version 0.4.9 (2021/07/16)

### Issues Closed

#### New Features

* [#83](https://codeberg.org/FitTrackee/FitTrackee/issues/83) - allow using configured tile server to generate static maps  
  **Note**: to keep using the default tile server, set environment variable `DEFAULT_STATICMAP` to `True`
* [#81](https://codeberg.org/FitTrackee/FitTrackee/issues/81) - display remaining characters in textarea

#### Bugs Fixed

* [#82](https://codeberg.org/FitTrackee/FitTrackee/issues/82) - a user can not modify his birth day
* [#80](https://codeberg.org/FitTrackee/FitTrackee/issues/80) - can not save notes with control characters

In this release 4 issues were closed.


## Version 0.4.8 (2021/07/03)

### Issues Closed

#### Bugs Fixed

* [#79](https://codeberg.org/FitTrackee/FitTrackee/issues/79) - Fails to start after make rebuild

In this release 1 issue was closed.


## Version 0.4.7 (2021/04/07)

### Issues Closed

#### Bugs Fixed

* [#75](https://codeberg.org/FitTrackee/FitTrackee/issues/75) - Workouts on the same day are not displayed in right order

### Misc

* Update Python and Javascript dependencies  
**IMPORTANT**: Due to [SQLAlchemy update (1.4+)](https://docs.sqlalchemy.org/en/14/changelog/changelog_14.html#change-3687655465c25a39b968b4f5f6e9170b), engine URLs starting with `postgres://` are no longer supported. Please update `DATABASE_URL` with `postgresql://`.

In this release 1 issue was closed.


## Version 0.4.6 (2021/02/21)

### Issues Closed

#### Bugs Fixed

* [#72](https://codeberg.org/FitTrackee/FitTrackee/issues/72) - Error message when file exceeding size is incorrect
* [#71](https://codeberg.org/FitTrackee/FitTrackee/issues/71) - max size or max number of files must be greater than 0
* [#70](https://codeberg.org/FitTrackee/FitTrackee/issues/70) - max size for an archive must not be less than uploaded files max size

In this release 3 issues were closed.


## Version 0.4.5 (2021/02/17)

### Issues Closed

#### Bugs Fixed

* [#66](https://codeberg.org/FitTrackee/FitTrackee/issues/66) - invalid gpx limit used when importing zip archive
* [#64](https://codeberg.org/FitTrackee/FitTrackee/issues/64) - Only 50 workouts per month shown in calendar

In this release 2 issues were closed.


## Version 0.4.4 (2021/01/31)

### Issues Closed

#### Bugs Fixed

* [#62](https://codeberg.org/FitTrackee/FitTrackee/issues/62) - Error when sending reset password email

### Misc

* Refactoring before introducing new features.
* Add docker files for evaluation purposes.

In this release 1 issue was closed.


## Version 0.4.3 (2021/01/10)

### Issues Closed

#### New Features

* [#58](https://codeberg.org/FitTrackee/FitTrackee/issues/58) - Standardize terms used for workouts  
**Note:** Database model, upload directory for workouts and API endpoints are also updated.

#### Bugs Fixed

* [#59](https://codeberg.org/FitTrackee/FitTrackee/issues/59) - No message displayed on uploading image error

In this release 2 issues were closed.


## Version 0.4.2 (2021/01/03)

### Misc

No new features in this release, only some refactorings before introducing 
new features.


## Version 0.4.1 (2020/12/31)

### Issues Closed

#### New Features

* [#57](https://codeberg.org/FitTrackee/FitTrackee/issues/57) - Use uuid for activities

In this release 1 issue was closed.


## Version 0.4.0 - FitTrackee on PyPI (2020/09/19)

This version introduces some major changes:
- Installation becomes more easy. **FitTrackee** can be now be installed from PyPi.  
⚠️ Warning: please read [installation documentation](https://docs.fittrackee.org/en/installation/index.html), some environment variables and files have been renamed.
- It's now possible to change the tile provider for maps. The default tile server is now **OpenStreetMap**'s standard tile layer (replacing **ThunderForest Outdoors**), 
see [Map tile server in documentation](https://docs.fittrackee.org/en/installation/map_tile_server.html).

### Issues Closed

#### New Features

* [#54](https://codeberg.org/FitTrackee/FitTrackee/issues/54) - Tile server can be changed
* [#53](https://codeberg.org/FitTrackee/FitTrackee/issues/53) - Simplify FitTrackee installation

In this release 2 issues were closed.


## Version 0.3.0 - Administration (2020/07/15)

This version introduces some major changes:
- FitTrackee administration is now available (see [documentation](https://docs.fittrackee.org/en/features/administration.html))  
⚠️ Warning: some application parameters move from environment variables to database (see [installation](https://docs.fittrackee.org/en/installation/environments_variables.html)).
- in order to send emails, Redis is now a mandatory dependency

### Issues Closed

#### New Features

* [#50](https://codeberg.org/FitTrackee/FitTrackee/issues/50) - A user can reset his password
* [#17](https://codeberg.org/FitTrackee/FitTrackee/issues/17) - A user can delete his account
* [#15](https://codeberg.org/FitTrackee/FitTrackee/issues/15) - Complete the administration

In this release 3 issues were closed.


## Version 0.2.5 - Fix and improvements (2020/01/31)

### Misc

This version contains minor fix and improvements on client side:
* [4c3fc34](https://codeberg.org/FitTrackee/FitTrackee/commit/4c3fc343d51b9c27d3ebab71df648bcf7d7bae59) - empty user data on logout
* [34614d5](https://codeberg.org/FitTrackee/FitTrackee/commit/34614d5a6c29f4911d92db33d36fe95721b39f33) - add spinner on loading activities
* [b862a77](https://codeberg.org/FitTrackee/FitTrackee/commit/b862a77344abbb07d98fe3ce8b157b5cef0e8d1c), 
[2e1ee2c](https://codeberg.org/FitTrackee/FitTrackee/commit/2e1ee2c7a1456eb2fe0c0255959c695cc7908975) -
add URL interceptors to simplify routes definition


## Version 0.2.4 - Minor fix (2020/01/30)

### Issues Closed

#### Bugs Fixed

* [#47](https://codeberg.org/FitTrackee/FitTrackee/issues/47) - timezone drop-down is not displayed correctly
* [#46](https://codeberg.org/FitTrackee/FitTrackee/issues/46) - calendar cannot display more than 5 or 6 activities on the same day

In this release 2 issues were closed.


## Version 0.2.3 - FitTrackee available in French (2019/12/29)

### Issues Closed

#### New Features

* [#43](https://codeberg.org/FitTrackee/FitTrackee/issues/43) - Display weekend days with a different background color on calendar
* [#40](https://codeberg.org/FitTrackee/FitTrackee/issues/40) - Localize FitTrackee (i18n)

#### Bugs Fixed

* [#44](https://codeberg.org/FitTrackee/FitTrackee/issues/44) - Cannot edit an activity that does not have a gpx file

In this release 3 issues were closed.


## Version 0.2.2 - Statistics fix (2019/09/23)

### Issues Closed

#### Bugs Fixed

* [#41](https://codeberg.org/FitTrackee/FitTrackee/issues/41) - User statistics are incorrect

In this release 1 issue was closed.

## Version 0.2.1 - Fix and improvements (2019/09/01)

### Issues Closed

#### New Features

* [#4](https://codeberg.org/FitTrackee/FitTrackee/issues/4) - Show points on the map when mouse over the chart
* [#14](https://codeberg.org/FitTrackee/FitTrackee/issues/14) - Display segments informations
* [#21](https://codeberg.org/FitTrackee/FitTrackee/issues/21) - Document the API
* [#23](https://codeberg.org/FitTrackee/FitTrackee/issues/23) - The user can choose the first day of the week
* [#36](https://codeberg.org/FitTrackee/FitTrackee/issues/36) - Disable user registration
* [#33](https://codeberg.org/FitTrackee/FitTrackee/issues/33) - Add file size limit on file upload
* [#37](https://codeberg.org/FitTrackee/FitTrackee/issues/37) - Display map on activities list

#### Bugs Fixed

* [#34](https://codeberg.org/FitTrackee/FitTrackee/issues/34) - Weather is not displayed anymore 

### Misc

* **[Poetry](https://poetry.eustace.io/)** replaces **[pipenv](https://docs.pipenv.org)** for Python packages management

In this release 8 issues were closed.


## Version 0.2.0 - Statistics (2019/07/07)

### Issues Closed

#### New Features

* [#13](https://codeberg.org/FitTrackee/FitTrackee/issues/13) - Detailed statistics

### Misc

* Update dependencies

In this release 1 issue was closed.


## Version 0.1.1 - Fix and improvements (2019/02/07)

### Issues Closed

#### New Features

* [#25](https://codeberg.org/FitTrackee/FitTrackee/issues/25) - Display records on calendar
* [#22](https://codeberg.org/FitTrackee/FitTrackee/issues/22) - Add a total on current month statistics

#### Bugs Fixed

* [#31](https://codeberg.org/FitTrackee/FitTrackee/issues/31) - Use moving duration for stats
* [#29](https://codeberg.org/FitTrackee/FitTrackee/issues/29) - Pause duration calculation with segments
* [#28](https://codeberg.org/FitTrackee/FitTrackee/issues/28) - Error on uploading gpx file
* [#26](https://codeberg.org/FitTrackee/FitTrackee/issues/26) - Total is incorrect in tooltip when duration is displayed
* [#24](https://codeberg.org/FitTrackee/FitTrackee/issues/24) - Some distances are not displayed correctly on current month statistics

In this release 7 issues were closed.


## Version 0.1.0 - First release 🎉 (2018-07-04)

**Features:**
- Account creation (only standard user, not admin)
- 6 sports supported:
   - Cycling (Sport)
   - Cycling (Transport)
   - Hiking
   - Mountain Biking
   - Running
   - Walking 
- Activity creation by uploading a gpx file. An activity can even be created without gpx (the user must enter date, time, duration and distance)
- Activity edition and deletion
- An activity can be displayed with map (if with gpx), weather (if the DarkSky API key is provided) and charts (speed and elevation)
- A user can add a note
- Month calendar with activities
- Current month statistics
- Records by sports:
   - average speed
   - farthest distance
   - longest duration
   - maximum speed
- Activities list and search


**Notes:**
- only activity owner can see his activity
- no administration for now

➡️ more informations: see [documentation](https://docs.fittrackee.org/) and [current issues](https://codeberg.org/FitTrackee/FitTrackee/issues)


### Issues Closed

#### New Features

* [#11](https://codeberg.org/FitTrackee/FitTrackee/issues/11) - Timezone support
* [#10](https://codeberg.org/FitTrackee/FitTrackee/issues/10) - Add a note to an activity
* [#9](https://codeberg.org/FitTrackee/FitTrackee/issues/9) - User statistics on dashboard
* [#8](https://codeberg.org/FitTrackee/FitTrackee/issues/8) - Add weather to activities
* [#3](https://codeberg.org/FitTrackee/FitTrackee/issues/3) - Search filter for activities
* [#2](https://codeberg.org/FitTrackee/FitTrackee/issues/2) - Calendar to view activities

In this release 6 issues were closed.
