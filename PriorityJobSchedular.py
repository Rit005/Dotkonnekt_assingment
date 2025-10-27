def schedule_jobs(jobs):
    jobs = [dict(job) for job in jobs]
    
    # Sort jobs first by arrival time, then by job_id
    jobs.sort(key=lambda job: (job['arrival_time'], job['job_id']))

    result =[]
    queue=[]
    time = jobs[0]['arrival_time'] if jobs else 0
    index = 0
    total =len(jobs)

    #loop until all jobs are scheduled
    while len(result) <total:
        while index < total and jobs[index]['arrival_time'] <= time:
            queue.append(jobs[index])
            index += 1

        if not queue:
            if index< total:
                time=jobs[index]['arrival_time']
                continue
            break

        # sort queue by priority (higher first)
        queue.sort(key=lambda job: (-job['priority'],job['job_id']))

        current_job=queue.pop(0)
        result.append(current_job['job_id'])
        time += 1

    return result

if __name__ == "__main__":
    # sample jobs
    sample_jobs = [
        {"job_id": 1, "priority": 3, "arrival_time": 2},
        {"job_id": 2, "priority": 4, "arrival_time": 1},
        {"job_id": 3, "priority": 4, "arrival_time": 2}
    ]

    print(f"{'Job ID':<10}{'Priority':<10}{'Arrival':<10}")
    for job in sample_jobs:
        print(f"{job['job_id']:<10}{job['priority']:<10}{job['arrival_time']:<10}")

    execution_order = schedule_jobs(sample_jobs)

    print("\nExecution Order (by Job ID):")
    print(" -> ".join(map(str, execution_order)))
