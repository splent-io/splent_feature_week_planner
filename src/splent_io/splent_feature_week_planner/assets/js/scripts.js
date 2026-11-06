// Entry point for splent_feature_week_planner frontend assets.
// Add your JavaScript here. Webpack compiles this into assets/dist/splent_feature_week_planner.bundle.js
//
// To load the compiled bundle in the product layout, register it in hooks.py:
//
//   from splent_framework.hooks.template_hooks import register_template_hook
//   from flask import url_for
//
//   def week_planner_scripts():
//       return '<script src="' + url_for("week_planner.assets", subfolder="dist", filename="splent_feature_week_planner.bundle.js") + '"></script>'
//
//   register_template_hook("layout.scripts", week_planner_scripts)
