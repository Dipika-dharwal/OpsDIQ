import {render,fireEvent,screen} from '@testing-library/react'
import {expect,test,vi} from 'vitest'
import {empty,type Column} from '../../types'
import {Filters} from './Filters'
test('empty selection differs from removing a predicate',()=>{
  const change=vi.fn()
  const column:Column={id:'c0',kind:'category',inferred:'category',name:'Group',choices:['A','B'],control:'in',missing:0,invalid:0,unique:2,stats:''}
  render(<Filters columns={[column]} value={empty()} change={change}/>)
  fireEvent.click(screen.getByText('Group'))
  fireEvent.click(screen.getByText('Clear all'))
  expect(change).toHaveBeenCalledWith({join:'and',items:[{field:'c0',mode:'in',values:[]}]})
  fireEvent.click(screen.getByText('Select all'))
  expect(change).toHaveBeenLastCalledWith(empty())
})
