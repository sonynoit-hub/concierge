const menu = document.querySelector('header details')
document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false })
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu.open) {
    menu.open = false
    menu.querySelector('summary').focus()
  }
})

function setup(form) {
  const message = form.elements.message
  const submit = form.querySelector('#submit')
  const copy = form.querySelector('#copy')
  const status = form.querySelector('[role=status]')
  const fallback = form.querySelector('#fallback')
  const preview = form.dataset.mode === 'preview'
  const fields = () => Object.fromEntries(new FormData(form))
  const body = () => [...form.querySelectorAll('label')].map(label => {
    const field = label.querySelector('input,textarea,select')
    if (!field.value.trim()) return ''
    const value = field.selectedOptions ? field.selectedOptions[0].textContent : field.value
    return label.firstChild.textContent + ' — ' + value
  }).filter(Boolean).join('\n')
  function validate() {
    message.setCustomValidity(message.value.trim() ? '' : form.dataset.invalid)
    return form.reportValidity()
  }
  form.addEventListener('input', () => {
    message.setCustomValidity('')
    status.textContent = ''
    fallback.hidden = true
  })
  document.querySelectorAll('[data-plan],.custom').forEach(link => {
    link.onclick = () => {
      form.elements.package.value = link.dataset.plan || 'custom'
      form.dispatchEvent(new Event('input'))
    }
  })
  copy.onclick = async () => {
    if (!validate()) return
    try {
      await navigator.clipboard.writeText(body())
      status.textContent = copy.dataset.ok
    } catch {
      fallback.hidden = false
      fallback.value = body()
      fallback.select()
    }
  }
  form.onsubmit = async e => {
    e.preventDefault()
    if (preview || submit.disabled || !validate()) return
    submit.disabled = true
    const payload = JSON.stringify({...fields(), lang: document.documentElement.lang})
    try {
      const result = await fetch(form.action, {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: payload, signal: AbortSignal.timeout(25000)
      })
      if (!result.ok || !(await result.json()).sent) throw Error()
      if (payload === JSON.stringify({...fields(), lang: document.documentElement.lang})) form.reset()
      status.textContent = form.dataset.ok
    } catch {
      status.textContent = form.dataset.error
    } finally { submit.disabled = false }
  }
  if (preview) submit.onclick = () => {
    if (validate()) location.href = 'mailto:?subject=First%20Shot%20Japan&body=' + encodeURIComponent(body())
  }
  copy.disabled = submit.disabled = false
}
const inquiry = document.querySelector('form')
if (inquiry) setup(inquiry)
