from flask_wtf import FlaskForm
from wtforms import SubmitField


class SplentFeatureWeekPlannerForm(FlaskForm):
    submit = SubmitField("Save splent_feature_week_planner")
