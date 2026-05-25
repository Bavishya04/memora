import React, { useState, useEffect } from 'react';
import { Check, Trash2, Plus, AlertCircle } from 'lucide-react';

const SmartPlannerPage = () => {
  const [tasks, setTasks] = useState([]);
  const [todayTasks, setTodayTasks] = useState([]);
  const [completedTasks, setCompletedTasks] = useState([]);
  const [upcomingTasks, setUpcomingTasks] = useState([]);
  const [multiDayTasks, setMultiDayTasks] = useState([]);
  const [showAddTask, setShowAddTask] = useState(false);
  const [progress, setProgress] = useState({
    total: 0,
    completed: 0,
    today: 0,
    todayCompleted: 0,
    percentage: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // New task form state
  const [newTask, setNewTask] = useState({
    task_text: '',
    start_date: new Date().toISOString().split('T')[0],
    end_date: '',
    deadline: '',
    priority: 'medium'
  });

  // Fetch tasks from backend
  const fetchTasks = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token');
      
      const [tasksRes, progressRes] = await Promise.all([
        fetch('http://localhost:8000/tasks', {
          headers: { 'Authorization': `Bearer ${token}` }
        }),
        fetch('http://localhost:8000/task-progress', {
          headers: { 'Authorization': `Bearer ${token}` }
        })
      ]);

      if (!tasksRes.ok || !progressRes.ok) {
        throw new Error('Failed to fetch tasks');
      }

      const tasksData = await tasksRes.json();
      const progressData = await progressRes.json();

      // Organize tasks
      const today = new Date().toISOString().split('T')[0];
      const organized = {
        today: [],
        upcoming: [],
        multiDay: [],
        completed: []
      };

      tasksData.forEach(task => {
        if (task.completed) {
          organized.completed.push(task);
        } else if (task.end_date && task.end_date !== task.start_date) {
          organized.multiDay.push(task);
        } else if (task.start_date === today) {
          organized.today.push(task);
        } else {
          organized.upcoming.push(task);
        }
      });

      setTasks(tasksData);
      setTodayTasks(organized.today.sort((a, b) => priorityValue(b.priority) - priorityValue(a.priority)));
      setMultiDayTasks(organized.multiDay.sort((a, b) => new Date(a.start_date) - new Date(b.start_date)));
      setUpcomingTasks(organized.upcoming.sort((a, b) => new Date(a.start_date) - new Date(b.start_date)));
      setCompletedTasks(organized.completed);
      setProgress(progressData);
      setError(null);
    } catch (err) {
      console.error('Error fetching tasks:', err);
      setError('Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  const priorityValue = (priority) => {
    const values = { high: 3, medium: 2, low: 1 };
    return values[priority] || 0;
  };

  // Add new task
  const handleAddTask = async (e) => {
    e.preventDefault();
    
    if (!newTask.task_text.trim()) {
      setError('Task text is required');
      return;
    }

    try {
      const token = localStorage.getItem('access_token');
      
      const response = await fetch('http://localhost:8000/add-task', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(newTask)
      });

      if (!response.ok) {
        throw new Error('Failed to add task');
      }

      // Reset form and fetch updated tasks
      setNewTask({
        task_text: '',
        start_date: new Date().toISOString().split('T')[0],
        end_date: '',
        deadline: '',
        priority: 'medium'
      });
      setShowAddTask(false);
      await fetchTasks();
    } catch (err) {
      setError('Failed to add task');
      console.error(err);
    }
  };

  // Complete task
  const handleCompleteTask = async (taskId) => {
    try {
      const token = localStorage.getItem('access_token');
      
      const response = await fetch(`http://localhost:8000/complete-task/${taskId}`, {
        method: 'PUT',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!response.ok) {
        throw new Error('Failed to complete task');
      }

      await fetchTasks();
    } catch (err) {
      setError('Failed to complete task');
      console.error(err);
    }
  };

  // Delete task
  const handleDeleteTask = async (taskId) => {
    if (!window.confirm('Are you sure you want to delete this task?')) {
      return;
    }

    try {
      const token = localStorage.getItem('access_token');
      
      const response = await fetch(`http://localhost:8000/delete-task/${taskId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!response.ok) {
        throw new Error('Failed to delete task');
      }

      await fetchTasks();
    } catch (err) {
      setError('Failed to delete task');
      console.error(err);
    }
  };

  // Priority badge color
  const getPriorityColor = (priority) => {
    const colors = {
      high: 'bg-red-500',
      medium: 'bg-yellow-500',
      low: 'bg-green-500'
    };
    return colors[priority] || 'bg-gray-500';
  };

  const getPriorityTextColor = (priority) => {
    const colors = {
      high: 'text-red-500',
      medium: 'text-yellow-500',
      low: 'text-green-500'
    };
    return colors[priority] || 'text-gray-500';
  };

  // Task card component
  const TaskCard = ({ task, showCheckbox = true, onComplete, onDelete }) => (
    <div className="bg-gray-900 border border-gray-700 rounded-lg p-4 hover:border-gold transition-colors">
      <div className="flex items-start gap-3">
        {showCheckbox && (
          <button
            onClick={() => onComplete(task.id)}
            className="mt-1 w-6 h-6 rounded border-2 border-gold hover:bg-gold transition-colors flex-shrink-0"
          >
            <Check size={16} className="text-black" />
          </button>
        )}
        <div className="flex-1 min-w-0">
          <h3 className="text-gray-100 font-medium truncate">{task.task_text}</h3>
          <div className="flex flex-wrap gap-2 mt-2 items-center">
            <span className={`inline-block px-2 py-1 text-xs rounded font-semibold text-white ${getPriorityColor(task.priority)}`}>
              {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
            </span>
            <span className="text-xs text-gray-400">📅 {task.start_date}</span>
            {task.deadline && <span className="text-xs text-gray-400">⏰ {new Date(task.deadline).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>}
          </div>
          {task.end_date && task.end_date !== task.start_date && (
            <p className="text-xs text-gold mt-1">Multi-day: {task.start_date} to {task.end_date}</p>
          )}
        </div>
        <button
          onClick={() => onDelete(task.id)}
          className="text-gray-500 hover:text-red-500 transition-colors flex-shrink-0"
        >
          <Trash2 size={18} />
        </button>
      </div>
    </div>
  );

  useEffect(() => {
    fetchTasks();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-black">
        <div className="text-gold text-xl">Loading tasks...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-black p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gold mb-2">Smart Task Planner</h1>
          <p className="text-gray-400">Organize, prioritize, and track your daily tasks</p>
        </div>

        {/* Error message */}
        {error && (
          <div className="bg-red-900 border border-red-700 rounded-lg p-4 mb-6 flex gap-2 items-center">
            <AlertCircle className="text-red-500" size={20} />
            <span className="text-red-200">{error}</span>
          </div>
        )}

        {/* Progress Bar */}
        <div className="bg-gray-900 border border-gray-700 rounded-lg p-6 mb-8">
          <div className="flex justify-between items-center mb-2">
            <h2 className="text-lg font-semibold text-gray-100">Daily Progress</h2>
            <span className="text-gold font-bold">{progress.todayCompleted} / {progress.today}</span>
          </div>
          <div className="w-full bg-gray-800 rounded-full h-3 overflow-hidden">
            <div
              className="bg-gold h-full transition-all duration-300"
              style={{ width: `${progress.today > 0 ? (progress.todayCompleted / progress.today * 100) : 0}%` }}
            />
          </div>
          <p className="text-xs text-gray-400 mt-2">Overall: {progress.completed} / {progress.total} tasks completed ({progress.percentage}%)</p>
          
          {/* Motivational message */}
          {progress.today > progress.todayCompleted && (
            <div className="mt-4 p-3 bg-blue-900 bg-opacity-30 border border-blue-700 rounded text-blue-200 text-sm">
              💡 You have {progress.today - progress.todayCompleted} task{progress.today - progress.todayCompleted !== 1 ? 's' : ''} remaining. Let's complete them together!
            </div>
          )}
          {progress.today === progress.todayCompleted && progress.today > 0 && (
            <div className="mt-4 p-3 bg-green-900 bg-opacity-30 border border-green-700 rounded text-green-200 text-sm">
              🎉 Excellent! You've completed all tasks for today!
            </div>
          )}
        </div>

        {/* Add Task Button */}
        <div className="mb-8">
          <button
            onClick={() => setShowAddTask(!showAddTask)}
            className="flex items-center gap-2 bg-gold text-black px-6 py-3 rounded-lg font-semibold hover:bg-yellow-400 transition-colors"
          >
            <Plus size={20} /> Add Task
          </button>
        </div>

        {/* Add Task Form */}
        {showAddTask && (
          <form onSubmit={handleAddTask} className="bg-gray-900 border border-gold rounded-lg p-6 mb-8">
            <h3 className="text-xl font-semibold text-gold mb-4">Create New Task</h3>
            
            <div className="space-y-4">
              <div>
                <label className="block text-gray-300 text-sm font-medium mb-2">Task Description *</label>
                <input
                  type="text"
                  value={newTask.task_text}
                  onChange={(e) => setNewTask({ ...newTask, task_text: e.target.value })}
                  placeholder="What do you need to do?"
                  className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2 text-gray-100 placeholder-gray-500 focus:border-gold focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-gray-300 text-sm font-medium mb-2">Start Date *</label>
                  <input
                    type="date"
                    value={newTask.start_date}
                    onChange={(e) => setNewTask({ ...newTask, start_date: e.target.value })}
                    className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2 text-gray-100 focus:border-gold focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-gray-300 text-sm font-medium mb-2">End Date (for multi-day)</label>
                  <input
                    type="date"
                    value={newTask.end_date}
                    onChange={(e) => setNewTask({ ...newTask, end_date: e.target.value })}
                    className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2 text-gray-100 focus:border-gold focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-gray-300 text-sm font-medium mb-2">Deadline</label>
                  <input
                    type="datetime-local"
                    value={newTask.deadline}
                    onChange={(e) => setNewTask({ ...newTask, deadline: e.target.value })}
                    className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2 text-gray-100 focus:border-gold focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-gray-300 text-sm font-medium mb-2">Priority</label>
                  <select
                    value={newTask.priority}
                    onChange={(e) => setNewTask({ ...newTask, priority: e.target.value })}
                    className="w-full bg-gray-800 border border-gray-700 rounded px-4 py-2 text-gray-100 focus:border-gold focus:outline-none"
                  >
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                  </select>
                </div>
              </div>
            </div>

            <div className="flex gap-2 mt-6">
              <button
                type="submit"
                className="flex-1 bg-gold text-black px-4 py-2 rounded font-semibold hover:bg-yellow-400 transition-colors"
              >
                Create Task
              </button>
              <button
                type="button"
                onClick={() => setShowAddTask(false)}
                className="flex-1 bg-gray-800 text-gray-300 px-4 py-2 rounded font-semibold hover:bg-gray-700 transition-colors"
              >
                Cancel
              </button>
            </div>
          </form>
        )}

        {/* Tasks Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Today's Tasks */}
          <div>
            <div className="flex items-center gap-2 mb-4">
              <h2 className="text-2xl font-bold text-gold">📅 Today's Tasks</h2>
              {todayTasks.length > 0 && (
                <span className="bg-gold text-black px-2 py-1 rounded text-sm font-semibold">
                  {todayTasks.filter(t => !t.completed).length} active
                </span>
              )}
            </div>
            {todayTasks.length === 0 ? (
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-8 text-center">
                <p className="text-gray-400">No tasks for today. Great job!</p>
              </div>
            ) : (
              <div className="space-y-3">
                {todayTasks.map(task => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    onComplete={handleCompleteTask}
                    onDelete={handleDeleteTask}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Upcoming Tasks */}
          <div>
            <div className="flex items-center gap-2 mb-4">
              <h2 className="text-2xl font-bold text-gold">🗓️ Upcoming Tasks</h2>
              {upcomingTasks.length > 0 && (
                <span className="bg-gold text-black px-2 py-1 rounded text-sm font-semibold">
                  {upcomingTasks.length}
                </span>
              )}
            </div>
            {upcomingTasks.length === 0 ? (
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-8 text-center">
                <p className="text-gray-400">No upcoming tasks scheduled</p>
              </div>
            ) : (
              <div className="space-y-3">
                {upcomingTasks.map(task => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    onComplete={handleCompleteTask}
                    onDelete={handleDeleteTask}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Multi-Day Tasks */}
          <div>
            <div className="flex items-center gap-2 mb-4">
              <h2 className="text-2xl font-bold text-gold">📊 Multi-Day Tasks</h2>
              {multiDayTasks.length > 0 && (
                <span className="bg-gold text-black px-2 py-1 rounded text-sm font-semibold">
                  {multiDayTasks.filter(t => !t.completed).length} active
                </span>
              )}
            </div>
            {multiDayTasks.length === 0 ? (
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-8 text-center">
                <p className="text-gray-400">No multi-day tasks</p>
              </div>
            ) : (
              <div className="space-y-3">
                {multiDayTasks.map(task => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    onComplete={handleCompleteTask}
                    onDelete={handleDeleteTask}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Completed Tasks */}
          <div>
            <div className="flex items-center gap-2 mb-4">
              <h2 className="text-2xl font-bold text-gold">✅ Completed Tasks</h2>
              {completedTasks.length > 0 && (
                <span className="bg-green-600 text-white px-2 py-1 rounded text-sm font-semibold">
                  {completedTasks.length}
                </span>
              )}
            </div>
            {completedTasks.length === 0 ? (
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-8 text-center">
                <p className="text-gray-400">No completed tasks yet</p>
              </div>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {completedTasks.map(task => (
                  <div
                    key={task.id}
                    className="bg-gray-900 border border-gray-700 rounded-lg p-4 opacity-75"
                  >
                    <div className="flex items-start gap-3">
                      <Check className="text-green-500 mt-1 flex-shrink-0" size={20} />
                      <div className="flex-1 min-w-0">
                        <h3 className="text-gray-400 line-through truncate">{task.task_text}</h3>
                        <span className="text-xs text-gray-500 block mt-1">📅 {task.start_date}</span>
                      </div>
                      <button
                        onClick={() => handleDeleteTask(task.id)}
                        className="text-gray-500 hover:text-red-500 transition-colors flex-shrink-0"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SmartPlannerPage;
