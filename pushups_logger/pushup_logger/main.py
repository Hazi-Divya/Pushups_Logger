from . import db
from .models import User , Workout
from flask import Blueprint , render_template, url_for ,redirect,request,flash,abort
from flask_login import login_required, current_user

main=Blueprint('main',__name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html',name=current_user.name)


@main.route('/new')
@login_required
def new_workout():
    return render_template('create_workout.html')


@main.route('/new', methods=['GET', 'POST'])
@login_required
def new_workout_post():
    if request.method == 'POST':
        pushups = request.form.get('pushups')
        comment = request.form.get('comment')

        workout = Workout(
            pushups=pushups,
            comment=comment,
            author=current_user
        )

        db.session.add(workout)
        db.session.commit()

        flash("Your workout has been added!")
        return redirect(url_for('main.profile'))

    return render_template('create_workout.html')


@main.route('/all')
@login_required
def user_workouts():
    page=request.args.get('page',1,type=int)
    user=User.query.filter_by(email=current_user.email).first_or_404()
    #workouts=user.workouts
    workouts= Workout.query.filter_by(author=user).paginate(page=page, per_page=4)
    #print(dir(workout_paginate))
    # print(workout_paginate.items)
    # print(workout_paginate.page)
    return render_template('all_workouts.html', workouts=workouts, user=user)

@main.route('/update/<int:workout_id>', methods=['GET', 'POST'])
@login_required
def update_workout(workout_id):
    workout = Workout.query.get_or_404(workout_id)

    if workout.author != current_user:
        abort(403)

    if request.method == 'POST':
        workout.pushups = request.form.get('pushups')
        workout.comment = request.form.get('comment')
        db.session.commit()
        flash("your workout has been updated!")
        return redirect(url_for('main.user_workouts'))
    return render_template('update_workout.html', workout=workout)


@main.route('/delete/<int:workout_id>')
@login_required
def delete_workout(workout_id):
    workout = Workout.query.get_or_404(workout_id)

    if workout.author != current_user:
        abort(403)

    db.session.delete(workout)
    db.session.commit()
    flash("your workout has been deleted!")
    return redirect(url_for('main.user_workouts'))
